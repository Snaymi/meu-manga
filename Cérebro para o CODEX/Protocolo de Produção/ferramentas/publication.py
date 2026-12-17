"""Safe publication of fully reviewed manga page candidates (protocol v1.7).

This module is the only writer in the local production toolchain. It does not
generate or edit images. It verifies evidence, stages an exact byte copy, and
publishes a new numbered PNG without replacing an existing page.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import struct
import sys
import zlib
from pathlib import Path
from typing import Any, Callable

import braincheck

PROTOCOL_VERSION = "1.7"
MAX_PNG_BYTES = 256 * 1024 * 1024
MAX_PNG_PIXELS = 100_000_000
MAX_DECODED_BYTES = 512 * 1024 * 1024
PASS_STATES = {"PASS", "APPROVED", "REVIEW_READY"}
FAIL_STATES = {"FAIL", "REJECTED", "BLOCKED_REVIEW", "NOT_VERIFIABLE"}


class PublicationError(ValueError):
    """A fail-closed validation or publication error."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def canonical_hash(value: Any) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest().upper()


def _paeth(a: int, b: int, c: int) -> int:
    estimate = a + b - c
    da, db, dc = abs(estimate - a), abs(estimate - b), abs(estimate - c)
    return a if da <= db and da <= dc else b if db <= dc else c


def _unfilter_row(scan: bytes, previous: bytes, filter_type: int, bytes_per_pixel: int) -> bytes:
    if filter_type not in (0, 1, 2, 3, 4):
        raise PublicationError(f"filtro PNG inválido: {filter_type}")
    result = bytearray(len(scan))
    for index, value in enumerate(scan):
        left = result[index - bytes_per_pixel] if index >= bytes_per_pixel else 0
        up = previous[index] if previous else 0
        upper_left = previous[index - bytes_per_pixel] if previous and index >= bytes_per_pixel else 0
        if filter_type == 0:
            predictor = 0
        elif filter_type == 1:
            predictor = left
        elif filter_type == 2:
            predictor = up
        elif filter_type == 3:
            predictor = (left + up) // 2
        else:
            predictor = _paeth(left, up, upper_left)
        result[index] = (value + predictor) & 0xFF
    return bytes(result)


def verify_png(path: Path, expected_sha256: str | None = None) -> dict[str, Any]:
    """Validate PNG chunk CRCs, zlib stream, scanline filters, dimensions and hash."""
    if not path.exists() or not path.is_file():
        raise PublicationError(f"imagem inexistente ou não é arquivo: {path}")
    if path.is_symlink():
        raise PublicationError(f"links simbólicos não são aceitos como imagem: {path}")
    size = path.stat().st_size
    if size <= 0 or size > MAX_PNG_BYTES:
        raise PublicationError(f"tamanho PNG inválido ou acima do limite operacional: {size}")
    data = path.read_bytes()
    signature = b"\x89PNG\r\n\x1a\n"
    if not data.startswith(signature):
        raise PublicationError("assinatura do arquivo não é PNG")
    digest = hashlib.sha256(data).hexdigest().upper()
    if expected_sha256 and digest != expected_sha256.upper():
        raise PublicationError("SHA-256 da candidata diverge do registro")

    offset = len(signature)
    width = height = bit_depth = color_type = interlace = None
    palette_entries = None
    idat = bytearray()
    idat_seen = idat_finished = False
    ended = False
    chunk_index = 0
    while offset < len(data):
        if offset + 12 > len(data):
            raise PublicationError("arquivo PNG truncado entre chunks")
        length = struct.unpack_from(">I", data, offset)[0]
        kind = data[offset + 4:offset + 8]
        end = offset + 12 + length
        if end > len(data):
            raise PublicationError("chunk PNG excede o tamanho do arquivo")
        payload = data[offset + 8:offset + 8 + length]
        crc_expected = struct.unpack_from(">I", data, offset + 8 + length)[0]
        crc_actual = zlib.crc32(kind + payload) & 0xFFFFFFFF
        if crc_actual != crc_expected:
            raise PublicationError(f"CRC inválido no chunk {kind.decode('ascii', 'replace')}")
        chunk_index += 1
        if chunk_index == 1 and kind != b"IHDR":
            raise PublicationError("IHDR precisa ser o primeiro chunk PNG")
        if kind == b"IHDR":
            if chunk_index != 1 or length != 13 or width is not None:
                raise PublicationError("IHDR ausente, duplicado ou malformado")
            width, height, bit_depth, color_type, compression, filter_method, interlace = struct.unpack(">IIBBBBB", payload)
            legal_depths = {0: {1, 2, 4, 8, 16}, 2: {8, 16}, 3: {1, 2, 4, 8},
                            4: {8, 16}, 6: {8, 16}}
            if (width < 1 or height < 1 or width * height > MAX_PNG_PIXELS
                    or color_type not in legal_depths or bit_depth not in legal_depths.get(color_type, set())
                    or compression != 0 or filter_method != 0 or interlace not in (0, 1)):
                raise PublicationError("dimensões ou parâmetros do IHDR inválidos")
        elif width is None:
            raise PublicationError("chunk anterior ao IHDR")
        elif kind == b"PLTE":
            if idat_seen or length == 0 or length % 3 or length > 768:
                raise PublicationError("PLTE inválido")
            palette_entries = length // 3
            if color_type == 3 and palette_entries > (1 << bit_depth):
                raise PublicationError("PLTE excede a profundidade de cor indexada")
        elif kind == b"IDAT":
            if idat_finished:
                raise PublicationError("chunks IDAT precisam ser contíguos")
            idat_seen = True
            idat.extend(payload)
            if len(idat) > MAX_PNG_BYTES:
                raise PublicationError("dados PNG comprimidos acima do limite operacional")
        elif kind == b"IEND":
            if length != 0 or ended:
                raise PublicationError("IEND inválido")
            ended = True
            offset = end
            if offset != len(data):
                raise PublicationError("bytes extras após IEND")
            break
        else:
            if idat_seen:
                idat_finished = True
            if kind == b"acTL":
                raise PublicationError("PNG animado não é aceito como página final")
            if kind[0] & 0x20 == 0:  # Unknown critical chunk.
                raise PublicationError(f"chunk crítico PNG desconhecido: {kind!r}")
        offset = end
    if not ended or not idat_seen or not idat:
        raise PublicationError("PNG sem IDAT ou IEND íntegro")
    if color_type == 3 and palette_entries is None:
        raise PublicationError("PNG indexado sem paleta PLTE")

    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    bits_per_pixel = channels * bit_depth
    passes = [(0, 0, 1, 1)] if interlace == 0 else [
        (0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4),
        (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2),
    ]
    layout: list[tuple[int, int, int]] = []
    expected_raw = 0
    for x0, y0, dx, dy in passes:
        pass_width = 0 if width <= x0 else (width - x0 + dx - 1) // dx
        pass_height = 0 if height <= y0 else (height - y0 + dy - 1) // dy
        row_bytes = (pass_width * bits_per_pixel + 7) // 8
        if pass_width and pass_height:
            layout.append((pass_width, pass_height, row_bytes))
            expected_raw += pass_height * (row_bytes + 1)
    if expected_raw > MAX_DECODED_BYTES:
        raise PublicationError("imagem decodificada excede o limite operacional")
    try:
        decoder = zlib.decompressobj()
        raw = decoder.decompress(bytes(idat), expected_raw + 1)
        if len(raw) > expected_raw or decoder.unconsumed_tail:
            raise PublicationError("fluxo PNG descomprime para mais bytes do que o IHDR permite")
        raw += decoder.flush()
    except zlib.error as exc:
        raise PublicationError(f"fluxo zlib PNG inválido: {exc}") from exc
    if (len(raw) != expected_raw or not decoder.eof or decoder.unused_data
            or decoder.unconsumed_tail):
        raise PublicationError("fluxo de pixels PNG truncado, excedente ou inconsistente")

    cursor = 0
    bytes_per_pixel = max(1, (bits_per_pixel + 7) // 8)
    for pass_width, pass_height, row_bytes in layout:
        previous = b""
        for _ in range(pass_height):
            filter_type = raw[cursor]
            scan = raw[cursor + 1:cursor + 1 + row_bytes]
            cursor += row_bytes + 1
            reconstructed = _unfilter_row(scan, previous, filter_type, bytes_per_pixel)
            if color_type == 3:
                for pixel in range(pass_width):
                    bit = pixel * bit_depth
                    shift = 8 - bit_depth - (bit % 8)
                    index = (reconstructed[bit // 8] >> shift) & ((1 << bit_depth) - 1)
                    if index >= (palette_entries or 0):
                        raise PublicationError("pixel indexado PNG referencia cor ausente em PLTE")
            previous = reconstructed
    if cursor != len(raw):
        raise PublicationError("dados de scanline PNG não foram decodificados por completo")
    return {"path": str(path), "sha256": digest, "width": width, "height": height,
            "format": "PNG", "bytes": size, "decoded": True}


def _json_artifact(path_value: Any, expected_hash: Any, base: Path) -> tuple[dict[str, Any], Path, str]:
    if not isinstance(path_value, str) or not path_value.strip():
        raise PublicationError("caminho de artefato JSON ausente")
    path = Path(path_value)
    if not path.is_absolute():
        path = base / path
    if path.is_symlink():
        raise PublicationError(f"links simbólicos não são aceitos como artefatos: {path}")
    path = path.resolve()
    if not path.exists() or not path.is_file():
        raise PublicationError(f"artefato JSON inexistente ou inválido: {path}")
    actual_hash = sha256_file(path)
    if not isinstance(expected_hash, str) or actual_hash != expected_hash.upper():
        raise PublicationError(f"SHA-256 do artefato diverge do pedido: {path.name}")
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        raise PublicationError(f"JSON ilegível em {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise PublicationError(f"raiz JSON deve ser objeto: {path.name}")
    return value, path, actual_hash


def _resolve_path(value: Any, base: Path, name: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise PublicationError(f"{name} ausente")
    path = Path(value)
    if not path.is_absolute():
        path = base / path
    if path.is_symlink():
        raise PublicationError(f"{name} não pode ser link simbólico")
    return path.resolve()


def _page_identity(manifest: dict[str, Any]) -> tuple[str, int]:
    chapter = manifest.get("chapter")
    number = manifest.get("page_number")
    if not isinstance(chapter, dict) or not isinstance(chapter.get("id"), str):
        raise PublicationError("chapter.id ausente no manifesto")
    if not isinstance(number, int) or isinstance(number, bool) or number < 1:
        raise PublicationError("page_number inválido no manifesto")
    return f"{chapter['id']}-P{number:03d}", number


def _find_candidate(manifest: dict[str, Any], candidate_id: Any) -> dict[str, Any]:
    candidates = manifest.get("candidates")
    if not isinstance(candidates, list):
        raise PublicationError("manifesto sem candidates válidas")
    matches = [item for item in candidates if isinstance(item, dict) and item.get("id") == candidate_id]
    if len(matches) != 1:
        raise PublicationError("candidate_id ausente ou duplicado no manifesto")
    return matches[0]


def _validate_review(review: dict[str, Any], *, page_id: str, page_number: int,
                     candidate_id: str, candidate_hash: str, manifest_hash: str,
                     exception_mode: bool) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    for key, expected in (("page_id", page_id), ("page_number", page_number),
                          ("candidate_id", candidate_id), ("candidate_sha256", candidate_hash),
                          ("manifest_sha256", manifest_hash)):
        if review.get(key) != expected:
            raise PublicationError(f"revisão não corresponde ao {key} da publicação")
    if review.get("review_complete") is not True:
        raise PublicationError("revisão técnica/artística não foi concluída")
    tech = review.get("technical_review")
    art = review.get("artistic_review")
    if not isinstance(tech, str) or not isinstance(art, str):
        raise PublicationError("revisão técnica e artística exigem estados textuais")
    if not exception_mode and (tech not in PASS_STATES or art not in PASS_STATES):
        raise PublicationError("publicação padrão exige revisão técnica e artística conformes")
    if exception_mode and (tech not in FAIL_STATES | PASS_STATES or art not in FAIL_STATES | PASS_STATES):
        raise PublicationError("estados de revisão incompletos ou desconhecidos não admitem exceção")
    findings = review.get("findings")
    if not isinstance(findings, list):
        raise PublicationError("revisão requer findings explícitos, mesmo quando vazios")
    seen: set[str] = set()
    blockers: list[dict[str, Any]] = []
    limits: list[dict[str, Any]] = []
    for finding in findings:
        if not isinstance(finding, dict) or not isinstance(finding.get("finding_id"), str):
            raise PublicationError("cada achado requer finding_id textual")
        finding_id = finding["finding_id"]
        if finding_id in seen:
            raise PublicationError(f"finding_id duplicado: {finding_id}")
        seen.add(finding_id)
        if not isinstance(finding.get("description"), str) or not finding["description"].strip():
            raise PublicationError(f"achado sem descrição: {finding_id}")
        if not isinstance(finding.get("evidence"), str) or not finding["evidence"].strip():
            raise PublicationError(f"achado sem evidência: {finding_id}")
        status = finding.get("result")
        if status == "FAIL" and finding.get("impact_material") is True:
            blockers.append(finding)
        elif status in {"NOT_VERIFIABLE", "NOT_APPLICABLE"}:
            limits.append(finding)
        elif status not in {"PASS", "ACCEPTABLE_VARIATION", "FAIL", "NOT_VERIFIABLE", "NOT_APPLICABLE"}:
            raise PublicationError(f"resultado de achado desconhecido: {finding_id}")
    if not exception_mode and blockers:
        raise PublicationError("falha material impede publicação padrão")
    return blockers, limits


def _validate_authorization(authorization: dict[str, Any], *, page_id: str, page_number: int,
                            candidate_id: str, candidate_hash: str, blockers: list[dict[str, Any]],
                            exception_mode: bool) -> tuple[str, str | None]:
    kind = authorization.get("type")
    status = authorization.get("status")
    evidence = authorization.get("evidence")
    author = authorization.get("authorized_by") or authorization.get("approved_by")
    if not isinstance(author, str) or not author.strip() or not isinstance(evidence, str) or not evidence.strip():
        raise PublicationError("autorização requer autor e evidência explícita")
    if exception_mode:
        if kind != "AUTHOR_EXCEPTION" or status != "AUTHOR_APPROVED_WITH_EXCEPTIONS":
            raise PublicationError("decisão excepcional do autor ausente")
        if authorization.get("scope") != "SINGLE_PAGE_CANDIDATE":
            raise PublicationError("exceção deve se limitar a uma candidata e página")
        if (authorization.get("page_id") != page_id or authorization.get("page_number") != page_number
                or authorization.get("candidate_id") != candidate_id
                or authorization.get("candidate_sha256") != candidate_hash):
            raise PublicationError("exceção não está vinculada à página, candidata e hash atuais")
        accepted = authorization.get("accepted_finding_ids")
        if not isinstance(accepted, list) or any(not isinstance(value, str) for value in accepted):
            raise PublicationError("accepted_finding_ids precisa ser lista de IDs")
        blocker_ids = {finding["finding_id"] for finding in blockers}
        if not blocker_ids or set(accepted) != blocker_ids or len(accepted) != len(blocker_ids):
            raise PublicationError("autor deve aceitar exatamente todos os bloqueios materiais documentados")
        decision_id = authorization.get("decision_id")
        if not isinstance(decision_id, str) or not decision_id.strip():
            raise PublicationError("decisão excepcional requer decision_id")
        return "AUTHOR_EXCEPTION", decision_id

    if kind not in {"BATCH_PRODUCTION", "INDIVIDUAL_PRODUCTION"} or status != "AUTHORIZED":
        raise PublicationError("autorização de produção válida ausente")
    if kind == "BATCH_PRODUCTION":
        batch_id = authorization.get("batch_id")
        pages = authorization.get("scope_pages")
        if (not isinstance(batch_id, str) or not batch_id.strip() or not isinstance(pages, list)
                or not pages or any(not isinstance(item, int) or isinstance(item, bool) or item < 1 for item in pages)
                or len(set(pages)) != len(pages) or page_number not in pages):
            raise PublicationError("página fora do escopo da autorização do lote")
        return kind, batch_id
    pages = authorization.get("scope_pages")
    if (not isinstance(pages, list) or len(pages) != 1 or pages[0] != page_number
            or not isinstance(authorization.get("authorization_id"), str)
            or not authorization["authorization_id"].strip()):
        raise PublicationError("página fora do escopo da autorização individual")
    return kind, authorization.get("authorization_id")


def _write_json_exclusive(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
    try:
        with path.open("xb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
    except FileExistsError:
        existing = path.read_bytes()
        if existing != payload:
            raise PublicationError(f"registro existente conflita com este evento: {path}")


def _link_no_replace(staging: Path, destination: Path) -> None:
    if os.name == "nt":
        # On Windows, os.rename within the same volume is atomic and raises if the
        # destination already exists. Never fall back to a replacing operation.
        os.rename(staging, destination)
        return
    # POSIX rename replaces existing targets; a same-volume hard link is atomic
    # and fails if destination already exists.
    os.link(staging, destination)
    staging.unlink()


def _event_id(payload: dict[str, Any]) -> str:
    stable = {key: payload[key] for key in (
        "page_id", "page_number", "candidate_id", "candidate_sha256", "destination",
        "authorization_type", "authorization_id", "authorization_sha256", "review_sha256",
    )}
    return canonical_hash(stable)


def _validate_sequence_names(route: Path) -> None:
    seen: dict[int, str] = {}
    for item in route.iterdir():
        match = re.fullmatch(r"(\d+)\.png", item.name, flags=re.IGNORECASE)
        if not match:
            continue
        number = int(match.group(1))
        expected_name = f"{number:03d}.png"
        if item.name != expected_name:
            raise PublicationError(f"nome de página não canônico na sequência: {item.name}")
        if item.is_symlink() or not item.is_file():
            raise PublicationError(f"entrada numerada não é arquivo regular: {item.name}")
        if number in seen:
            raise PublicationError(f"número de página duplicado na sequência: {seen[number]} e {item.name}")
        seen[number] = item.name


def evaluate_request(request: dict[str, Any], *, request_dir: Path | None = None,
                     expected_batch_id: str | None = None) -> dict[str, Any]:
    """Read and validate a publication request without writing any files."""
    base = (request_dir or Path.cwd()).resolve()
    if request.get("protocol_version") != PROTOCOL_VERSION:
        raise PublicationError("publication request precisa usar protocol_version 1.7")
    manifest, manifest_path, manifest_hash = _json_artifact(
        request.get("manifest_path"), request.get("manifest_sha256"), base)
    review, review_path, review_hash = _json_artifact(
        request.get("review_path"), request.get("review_sha256"), base)
    authorization, authorization_path, authorization_hash = _json_artifact(
        request.get("authorization_path"), request.get("authorization_sha256"), base)
    page_id, page_number = _page_identity(manifest)
    if request.get("page_id") != page_id or request.get("page_number") != page_number:
        raise PublicationError("pedido de publicação não corresponde ao manifesto")
    candidate_id = request.get("candidate_id")
    if not isinstance(candidate_id, str) or not candidate_id:
        raise PublicationError("candidate_id ausente")
    candidate = _find_candidate(manifest, candidate_id)
    raw_candidate_path = Path(str(candidate.get("path", "")))
    if raw_candidate_path.is_symlink():
        raise PublicationError("links simbólicos não são aceitos como candidata")
    candidate_path = raw_candidate_path
    if not candidate_path.is_absolute():
        candidate_path = manifest_path.parent / candidate_path
    candidate_path = candidate_path.resolve()
    try:
        candidate_path.relative_to(manifest_path.parent.resolve())
    except ValueError as exc:
        raise PublicationError("candidata precisa estar dentro do pacote externo do manifesto") from exc
    if candidate.get("status") == "REJECTED" and authorization.get("type") != "AUTHOR_EXCEPTION":
        raise PublicationError("candidata REJECTED exige decisão autoral excepcional")
    if manifest.get("protocol_version") not in {"1.6", "1.7"}:
        raise PublicationError("versão do manifesto não compatível com publicação v1.7")
    exception_mode = authorization.get("type") == "AUTHOR_EXCEPTION"
    expected_hash = candidate.get("sha256") or candidate.get("candidate_sha256")
    if not isinstance(expected_hash, str) or not re.fullmatch(r"[0-9A-Fa-f]{64}", expected_hash):
        raise PublicationError("candidata requer SHA-256 declarado")
    image = verify_png(candidate_path, expected_hash)
    if review_path.parent.resolve() == manifest_path.parent.resolve() and review_hash == manifest_hash:
        raise PublicationError("manifesto e revisão não podem compartilhar a mesma identidade de arquivo")
    if review.get("candidate_path") and Path(str(review["candidate_path"])).name != candidate_path.name:
        raise PublicationError("revisão aponta para outro arquivo candidato")
    blockers, limits = _validate_review(
        review, page_id=page_id, page_number=page_number, candidate_id=candidate_id,
        candidate_hash=expected_hash.upper(), manifest_hash=manifest_hash,
        exception_mode=exception_mode)
    authorization_type, authorization_id = _validate_authorization(
        authorization, page_id=page_id, page_number=page_number, candidate_id=candidate_id,
        candidate_hash=expected_hash.upper(), blockers=blockers, exception_mode=exception_mode)
    if expected_batch_id is not None and (authorization_type != "BATCH_PRODUCTION"
                                          or authorization_id != expected_batch_id):
        raise PublicationError("pedido de publicação não está vinculado ao lote em execução")
    if exception_mode and candidate.get("status") != "REJECTED":
        # An exceptional decision may be recorded for a borderline candidate, but
        # the review's original result must remain visible and unchanged.
        if not blockers:
            raise PublicationError("exceção sem divergências materiais documentadas")

    route = _resolve_path(request.get("sequence_route"), base, "sequence_route")
    destination = _resolve_path(request.get("destination_path"), base, "destination_path")
    if not route.exists() or not route.is_dir():
        raise PublicationError("destino oficial de sequência inexistente")
    if destination.parent != route or destination.name != f"{page_number:03d}.png":
        raise PublicationError("destino deve ser o nome numérico exato dentro da rota oficial")
    _validate_sequence_names(route)
    event_dir = _resolve_path(request.get("event_dir"), base, "event_dir")
    event = {
        "event_type": "OFFICIAL_PUBLICATION", "protocol_version": PROTOCOL_VERSION,
        "page_id": page_id, "page_number": page_number, "candidate_id": candidate_id,
        "candidate_sha256": expected_hash.upper(), "destination": str(destination),
        "destination_sha256": expected_hash.upper(), "publication_type":
            "AUTHOR_EXCEPTION" if exception_mode else "AUTONOMOUS_BATCH" if authorization_type == "BATCH_PRODUCTION" else "INDIVIDUAL",
        "production_authorization": authorization_type,
        "publication_status": "PUBLISHED_WITH_AUTHOR_EXCEPTIONS" if exception_mode else "PUBLISHED",
        "technical_review": review["technical_review"], "artistic_review": review["artistic_review"],
        "author_approval": ("AUTHOR_APPROVED_WITH_EXCEPTIONS" if exception_mode else
                            "NOT_REQUIRED_FOR_CONFORMING_BATCH_PAGE" if authorization_type == "BATCH_PRODUCTION" else
                            "NOT_REQUIRED_FOR_CONFORMING_INDIVIDUAL_PAGE"),
        "author_decision_id": authorization_id if exception_mode else None,
        "author_decision_evidence_sha256": authorization_hash if exception_mode else None,
        "author_accepted_finding_ids": authorization.get("accepted_finding_ids", []) if exception_mode else [],
        "accepted_deviations": ([{"finding_id": item["finding_id"],
                                   "description": item["description"], "evidence": item["evidence"]}
                                  for item in blockers] if exception_mode else []),
        "regeneration_avoided_by_author_decision":
            authorization.get("regeneration_avoided") is True if exception_mode else False,
        "technically_conforming": review["technical_review"] in PASS_STATES,
        "artistically_conforming": review["artistic_review"] in PASS_STATES,
        "published_with_exceptions": exception_mode,
        "unresolved_limits": limits, "batch_id": authorization.get("batch_id") if not exception_mode else None,
        "authorization_sha256": authorization_hash, "review_sha256": review_hash,
        "manifest_sha256": manifest_hash, "candidate_bytes": image["bytes"],
        "dimensions": {"width": image["width"], "height": image["height"]},
        "created_by": "publication.py",
    }
    event["event_id"] = _event_id({
        "page_id": page_id, "page_number": page_number, "candidate_id": candidate_id,
        "candidate_sha256": expected_hash.upper(), "destination": str(destination),
        "authorization_type": authorization_type, "authorization_id": authorization_id,
        "authorization_sha256": authorization_hash, "review_sha256": review_hash,
    })
    sequence = braincheck.inspect_sequence(route)
    if sequence.get("status") != "PRONTO":
        raise PublicationError("sequência oficial possui lacuna ou arquivo inválido")
    prepared_path = event_dir / f"{event['event_id']}.prepared.json"
    published_path = event_dir / f"{event['event_id']}.published.json"
    if sequence.get("next_page") != page_number:
        is_known_retry = (
            destination.exists()
            and page_number in sequence.get("pages", [])
            and (prepared_path.exists() or published_path.exists())
            and destination.is_file()
            and sha256_file(destination) == expected_hash.upper()
        )
        if not is_known_retry:
            raise PublicationError("sequência oficial não está no próximo número autorizado")
    elif destination.exists():
        raise PublicationError("destino já existe; publicação não sobrescreve arquivos")
    if destination.exists():
        verify_png(destination, expected_hash)
    if page_number > 1:
        previous = route / f"{page_number - 1:03d}.png"
        verify_png(previous)
    return {
        "status": "ELIGIBLE_WITH_AUTHOR_EXCEPTIONS" if exception_mode else "ELIGIBLE_STANDARD",
        "page_id": page_id, "page_number": page_number, "candidate_id": candidate_id,
        "candidate_path": candidate_path, "candidate_sha256": expected_hash.upper(),
        "destination": destination, "route": route, "event_dir": event_dir,
        "event": event, "manifest_path": manifest_path, "review_path": review_path,
        "authorization_path": authorization_path, "image": image,
        "blockers": blockers, "limits": limits, "sequence": sequence,
    }


def publish_request(request: dict[str, Any], *, request_dir: Path | None = None,
                    fault_at: str | None = None, expected_batch_id: str | None = None) -> dict[str, Any]:
    """Publish an exact candidate byte copy; fail closed and never overwrite."""
    eligible = evaluate_request(request, request_dir=request_dir, expected_batch_id=expected_batch_id)
    event = eligible["event"]
    event_dir = eligible["event_dir"]
    route = eligible["route"]
    destination = eligible["destination"]
    candidate = eligible["candidate_path"]
    event_id = event["event_id"]
    prepared_path = event_dir / f"{event_id}.prepared.json"
    published_path = event_dir / f"{event_id}.published.json"
    if published_path.exists():
        saved = json.loads(published_path.read_text(encoding="utf-8"))
        if saved.get("event_id") != event_id or not destination.exists():
            raise PublicationError("registro de publicação existente sem arquivo correspondente")
        if saved != event:
            raise PublicationError("registro de publicação foi alterado ou não corresponde às evidências atuais")
        verify_png(destination, event["destination_sha256"])
        return {"status": "ALREADY_PUBLISHED", "event_id": event_id,
                "destination": str(destination), "event": saved}

    event_dir.mkdir(parents=True, exist_ok=True)
    prepared = {**event, "publication_status": "PREPARED", "prepared_event_id": event_id}
    _write_json_exclusive(prepared_path, prepared)
    if fault_at == "after_prepare":
        return {"status": "INTERRUPTED_PREPARED", "event_id": event_id, "destination": str(destination)}

    if destination.exists():
        if destination.is_file() and sha256_file(destination) == event["candidate_sha256"] and prepared_path.exists():
            verify_png(destination, event["candidate_sha256"])
            completed = {**event, "publication_status": event["publication_status"]}
            _write_json_exclusive(published_path, completed)
            return {"status": "RESUMED_PUBLISHED", "event_id": event_id,
                    "destination": str(destination), "event": completed}
        raise PublicationError("destino apareceu durante a publicação; nenhum arquivo foi sobrescrito")

    staging = route / f".{destination.name}.{event_id}.staging"
    if staging.exists():
        verify_png(staging, event["candidate_sha256"])
    else:
        with candidate.open("rb") as source, staging.open("xb") as target:
            while True:
                block = source.read(1024 * 1024)
                if not block:
                    break
                target.write(block)
            target.flush()
            os.fsync(target.fileno())
        verify_png(staging, event["candidate_sha256"])
    if fault_at == "after_staging":
        return {"status": "INTERRUPTED_STAGED", "event_id": event_id, "destination": str(destination)}
    try:
        _link_no_replace(staging, destination)
    except FileExistsError as exc:
        raise PublicationError("destino criado concorrentemente; nenhum overwrite realizado") from exc
    except OSError as exc:
        raise PublicationError(f"sistema de arquivos não aceitou finalização atômica sem overwrite: {exc}") from exc
    verify_png(destination, event["destination_sha256"])
    if fault_at == "after_commit":
        return {"status": "INTERRUPTED_AFTER_COMMIT", "event_id": event_id,
                "destination": str(destination)}
    sequence = braincheck.inspect_sequence(route)
    if sequence.get("status") != "PRONTO" or eligible["page_number"] not in sequence.get("pages", []):
        committed = {**event, "publication_status": "SAVED_SEQUENCE_REVIEW_REQUIRED",
                     "sequence_result": sequence}
        _write_json_exclusive(event_dir / f"{event_id}.saved-sequence-review-required.json", committed)
        return {"status": "SAVED_SEQUENCE_REVIEW_REQUIRED", "event_id": event_id,
                "destination": str(destination), "event": committed}
    _write_json_exclusive(published_path, event)
    return {"status": event["publication_status"], "event_id": event_id,
            "destination": str(destination), "event": event, "sequence": sequence}


def main(argv: list[str] | None = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Publicação v1.7 de candidata validada, sem overwrite")
    parser.add_argument("request", type=Path, help="publication-request-v1.7.json externo")
    args = parser.parse_args(argv)
    if not args.request.exists() or not args.request.is_file():
        print(json.dumps({"status": "BLOCKED", "error": "pedido de publicação inexistente"}, ensure_ascii=False))
        return 2
    try:
        request = json.loads(args.request.read_text(encoding="utf-8-sig"))
        if not isinstance(request, dict):
            raise PublicationError("raiz JSON precisa ser objeto")
        result = publish_request(request, request_dir=args.request.parent)
    except (OSError, json.JSONDecodeError, PublicationError) as exc:
        print(json.dumps({"status": "BLOCKED", "error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    return 0 if result.get("status") in {"PUBLISHED", "PUBLISHED_WITH_AUTHOR_EXCEPTIONS", "ALREADY_PUBLISHED", "RESUMED_PUBLISHED"} else 2


if __name__ == "__main__":
    raise SystemExit(main())
