#!/usr/bin/env python3
"""Read-only preflight, review, sequence, and efficiency checks for protocol v1.6."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

PROTOCOL_VERSION = "1.6"
COMPATIBLE_PROTOCOL_VERSIONS = {"1.4", "1.5", PROTOCOL_VERSION}
MAX_GENERATION_CALLS_PER_PAGE = 3
REFERENCE_STATES = (
    "LOCALIZADA", "LIDA", "INSPECIONADA", "SELECIONADA",
    "PREPARADA PARA ENVIO", "ENVIADA", "ACEITA PELA FERRAMENTA",
    "NÃO VERIFICÁVEL", "VALIDADA NO RESULTADO",
)
STATE_ORDER = {name: index for index, name in enumerate(REFERENCE_STATES)}
REQUIRED_STAGES = REFERENCE_STATES[:5]
IMAGE_SIGNATURES = {
    ".png": (b"\x89PNG\r\n\x1a\n",), ".jpg": (b"\xff\xd8\xff",),
    ".jpeg": (b"\xff\xd8\xff",), ".webp": (b"RIFF",),
    ".gif": (b"GIF87a", b"GIF89a"), ".bmp": (b"BM",),
}

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()

def canonical_json_hash(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha256_bytes(payload)

def asl_profile_payload(asl: dict[str, Any]) -> dict[str, Any]:
    """Return the stable ASL profile fields covered by its declared fingerprint."""
    keys = ("profile_id", "version", "compatible_protocol_version", "control_domains", "controls",
            "style_reference_ids")
    return {key: asl.get(key) for key in keys}

def _resolve(base_dir: Path, raw_path: Any) -> Path | None:
    if not isinstance(raw_path, str) or not raw_path.strip():
        return None
    candidate = Path(raw_path)
    if not candidate.is_absolute():
        candidate = base_dir / candidate
    try:
        return candidate.resolve()
    except (OSError, RuntimeError):
        return candidate

def _file_problem(base_dir: Path, raw_path: Any, *, image: bool = False) -> str | None:
    path = _resolve(base_dir, raw_path)
    if path is None:
        return "caminho vazio ou inválido"
    if not path.exists():
        return f"arquivo inexistente: {raw_path}"
    if not path.is_file():
        return f"não é arquivo regular: {raw_path}"
    try:
        size = path.stat().st_size
    except OSError as exc:
        return f"não foi possível inspecionar {raw_path}: {exc}"
    if size == 0:
        return f"arquivo vazio: {raw_path}"
    if image:
        signatures = IMAGE_SIGNATURES.get(path.suffix.lower())
        if not signatures:
            return f"formato de imagem não reconhecido: {raw_path}"
        try:
            with path.open("rb") as stream:
                header = stream.read(12)
        except OSError as exc:
            return f"não foi possível ler {raw_path}: {exc}"
        if not any(header.startswith(signature) for signature in signatures):
            return f"extensão e conteúdo não correspondem a imagem reconhecida: {raw_path}"
    return None

def _fingerprint_payload(manifest: dict[str, Any]) -> dict[str, Any]:
    data = json.loads(json.dumps(manifest))
    for key in ("preflight", "validation", "candidates", "visual_review", "page_review",
                "trace", "attempts", "generation_policy"):
        data.pop(key, None)
    return data

def manifest_fingerprint(manifest: dict[str, Any]) -> str:
    """Fingerprint request and operational inputs, excluding result fields."""
    return canonical_json_hash(_fingerprint_payload(manifest))

def resolve_active_profile(profiles: list[dict[str, Any]], character_id: str, page_number: int) -> dict[str, Any] | None:
    """Absence does not close a profile interval; only an explicit end does."""
    matches = []
    for profile in profiles:
        if profile.get("character_id") != character_id:
            continue
        start, end = profile.get("valid_from_page"), profile.get("valid_to_page")
        if isinstance(start, int) and start <= page_number and (end is None or (isinstance(end, int) and page_number <= end)):
            matches.append(profile)
    return matches[0] if len(matches) == 1 else None

def _state_value(record: dict[str, Any], field: str) -> Any:
    if field in ("form", "outfit_id", "hairstyle_id"):
        return record.get(field)
    if field.startswith("temporary."):
        return record.get("temporary_state", {}).get(field.split(".", 1)[1])
    return None


ASL_CONTROL_DOMAINS = (
    "line_style", "line_weight_finish", "shading", "contrast", "textures",
    "palette_color_grading", "lighting", "detail_density", "typography",
    "speech_bubbles", "headers", "page_numbers", "editorial_identity",
)
VIL_REVIEW_CATEGORIES = (
    "FACE_IDENTITY", "HAIR_COLOR", "EYE_COLOR", "SPECIES_TRAITS",
    "OUTFIT_ACCESSORIES", "PERMANENT_SCARS", "TEMPORARY_INJURY",
    "ANATOMICAL_LATERALITY", "FORM_TRANSFORMATION", "PHYSICAL_MAGICAL_STATE",
)


def _visible_markdown_text(source: str) -> str:
    """Return visible words while preserving Unicode, punctuation, and escaped markers."""
    text = source.replace(r"\*", "\u0000ASTERISK\u0000").replace(r"\_", "\u0000UNDERSCORE\u0000")
    text = re.sub(r"(?<!\\)(\*\*|__|~~|`|\*|_)", "", text)
    return text.replace("\u0000ASTERISK\u0000", "*").replace("\u0000UNDERSCORE\u0000", "_")


def _v16_structural_checks(manifest: dict[str, Any]) -> tuple[list[str], list[str]]:
    """Validate v1.6 fields without inferring visual facts from absent pixels."""
    invalid: list[str] = []
    blockers: list[str] = []
    asl = manifest.get("asl")
    if not isinstance(asl, dict):
        invalid.append("campo ASL obrigatório ausente ou inválido")
        asl = {}
    domains = asl.get("control_domains")
    if (not isinstance(domains, list) or any(not isinstance(value, str) for value in domains)
            or set(domains) != set(ASL_CONTROL_DOMAINS)):
        invalid.append("ASL.control_domains deve enumerar todos os domínios v1.6")
    controls = asl.get("controls")
    if not isinstance(controls, dict) or set(controls) != set(ASL_CONTROL_DOMAINS):
        invalid.append("ASL.controls deve declarar todos os domínios v1.6")
    if asl.get("compatible_protocol_version") != PROTOCOL_VERSION:
        blockers.append("ASL incompatível com o protocolo v1.6")
    if not isinstance(asl.get("status"), str) or asl.get("status") not in {"PENDING_AUTHOR_APPROVAL", "APPROVED"}:
        invalid.append("ASL.status deve ser PENDING_AUTHOR_APPROVAL ou APPROVED")
    style_reference_ids = asl.get("style_reference_ids")
    if not isinstance(style_reference_ids, list) or any(not isinstance(ref_id, str) for ref_id in style_reference_ids):
        invalid.append("ASL.style_reference_ids deve ser lista de IDs")
    if asl.get("status") == "APPROVED" and not style_reference_ids:
        blockers.append("ASL aprovado sem referências próprias")

    profiles = manifest.get("profiles", [])
    if isinstance(profiles, list):
        for profile in profiles:
            if not isinstance(profile, dict):
                continue
            requirements = profile.get("vil_requirements")
            if (not isinstance(requirements, list) or any(not isinstance(value, str) for value in requirements)
                    or set(requirements) != set(VIL_REVIEW_CATEGORIES)):
                invalid.append(f"perfil {profile.get('id', '?')} deve declarar a matriz VIL v1.6")

    panels = manifest.get("panels", [])
    if isinstance(panels, list):
        panel_ids = [p.get("id") for p in panels if isinstance(p, dict)]
        reading_order = manifest.get("reading_order")
        if not isinstance(reading_order, list) or reading_order != panel_ids:
            blockers.append("reading_order deve preservar exatamente a ordem dos painéis do storyboard")
        for panel in panels:
            if not isinstance(panel, dict):
                continue
            panel_id = str(panel.get("id", "?"))
            expected_cast = panel.get("expected_cast_ids")
            actual_cast = [member.get("character_id") for member in panel.get("cast", [])
                           if isinstance(member, dict)] if isinstance(panel.get("cast"), list) else []
            if not isinstance(expected_cast, list) or any(not isinstance(cid, str) for cid in expected_cast):
                invalid.append(f"{panel_id}: expected_cast_ids deve ser lista de IDs")
            elif any(not isinstance(cid, str) for cid in actual_cast):
                invalid.append(f"{panel_id}: cast deve conter character_id textual")
            elif set(expected_cast) != set(actual_cast):
                blockers.append(f"{panel_id}: elenco do painel diverge de expected_cast_ids")

    request = manifest.get("request", {})
    text_items = request.get("text_items", []) if isinstance(request, dict) else []
    if not isinstance(text_items, list):
        invalid.append("request.text_items deve ser lista")
        text_items = []
    panel_map = {p.get("id"): p for p in panels
                 if isinstance(p, dict) and isinstance(p.get("id"), str)} if isinstance(panels, list) else {}
    refs = manifest.get("references", [])
    if not isinstance(refs, list):
        refs = []
    reference_map = {ref.get("id"): ref for ref in refs if isinstance(ref, dict) and isinstance(ref.get("id"), str)}
    for ref_id in style_reference_ids if isinstance(style_reference_ids, list) else []:
        if not isinstance(ref_id, str):
            continue
        ref = reference_map.get(ref_id)
        if not ref or ref.get("purpose") != "STYLE" or ref.get("character_id") is not None:
            blockers.append(f"ASL deve usar referência STYLE independente de personagem: {ref_id}")
    for ref in reference_map.values():
        delivery = ref.get("delivery")
        if not isinstance(delivery, dict):
            invalid.append(f"referência {ref.get('id', '?')} requer registro separado de entrega")
            continue
        allowed = {
            "prepared_status": {"PREPARED", "NOT_PREPARED", "UNKNOWN"},
            "attached_status": {"ATTACHED", "NOT_ATTACHED", "UNKNOWN"},
            "transmitted_status": {"TRANSMITTED", "NOT_TRANSMITTED", "UNKNOWN"},
            "tool_acceptance_status": {"ACCEPTED", "REJECTED", "UNKNOWN", "NOT_REPORTED"},
        }
        for field, values in allowed.items():
            value = delivery.get(field)
            if not isinstance(value, str) or value not in values:
                invalid.append(f"referência {ref.get('id', '?')}: {field} inválido")
        if delivery.get("attached_status") == "ATTACHED" and not delivery.get("attachment_evidence"):
            blockers.append(f"referência {ref.get('id', '?')} marcada anexada sem evidência")
        if delivery.get("transmitted_status") == "TRANSMITTED" and not delivery.get("transmission_evidence"):
            blockers.append(f"referência {ref.get('id', '?')} marcada transmitida sem evidência")
        if delivery.get("tool_acceptance_status") in ("ACCEPTED", "REJECTED") and not delivery.get("acceptance_evidence"):
            blockers.append(f"referência {ref.get('id', '?')} tem confirmação da ferramenta sem evidência")
    for index, item in enumerate(text_items, 1):
        if not isinstance(item, dict):
            invalid.append(f"request.text_items[{index}] deve ser objeto")
            continue
        for field in ("id", "panel_id", "kind", "source_text", "visible_text"):
            if not isinstance(item.get(field), str):
                invalid.append(f"request.text_items[{index}] requer {field} textual")
        if not all(isinstance(item.get(field), str) for field in ("source_text", "visible_text")):
            continue
        if _visible_markdown_text(item["source_text"]) != item["visible_text"]:
            blockers.append(f"texto {item.get('id', index)} diverge da fonte após conversão Markdown")
        if item["visible_text"] not in str(request.get("prepared_text", "")):
            blockers.append(f"texto {item.get('id', index)} ausente do pedido preparado")
        panel_id = item.get("panel_id")
        panel = panel_map.get(panel_id) if isinstance(panel_id, str) else None
        speaker_id = item.get("speaker_id")
        if item.get("kind") == "DIALOGUE":
            if not isinstance(speaker_id, str) or not speaker_id:
                blockers.append(f"texto {item.get('id', index)} sem locutor identificado")
            elif panel is None or speaker_id not in (panel.get("expected_cast_ids") or []):
                blockers.append(f"texto {item.get('id', index)} atribuído a personagem ausente no painel")

    transmission = request.get("transmission", {}) if isinstance(request, dict) else {}
    if (not isinstance(transmission, dict) or not isinstance(transmission.get("status"), str)
            or transmission.get("status") not in {"PENDING", "TRANSMITTED", "FAILED", "UNKNOWN"}):
        invalid.append("request.transmission.status ausente ou inválido")
    elif transmission.get("status") == "TRANSMITTED":
        transmitted_text = request.get("transmitted_text") if isinstance(request, dict) else None
        transmitted_hash = request.get("transmitted_sha256") if isinstance(request, dict) else None
        if not isinstance(transmitted_text, str) or transmitted_hash != sha256_bytes(transmitted_text.encode("utf-8")):
            blockers.append("hash do prompt efetivamente transmitido ausente ou divergente")
        if not transmission.get("evidence"):
            blockers.append("prompt marcado como transmitido sem evidência")
        elif isinstance(transmitted_text, str):
            for item in text_items:
                if isinstance(item, dict) and isinstance(item.get("visible_text"), str) \
                        and item["visible_text"] not in transmitted_text:
                    blockers.append(f"texto {item.get('id', '?')} ausente do prompt efetivamente transmitido")
        transmitted_ids = transmission.get("reference_ids")
        if not isinstance(transmitted_ids, list):
            invalid.append("request.transmission.reference_ids deve ser lista")
        elif any(not isinstance(ref_id, str) for ref_id in transmitted_ids):
            invalid.append("request.transmission.reference_ids deve conter IDs textuais")
    elif isinstance(request, dict) and (request.get("transmitted_text") is not None or request.get("transmitted_sha256")):
        blockers.append("prompt transmitido informado enquanto request.transmission não está TRANSMITTED")

    auth = manifest.get("authorization")
    if not isinstance(auth, dict):
        invalid.append("campo authorization obrigatório ausente ou inválido")
    elif not isinstance(auth.get("status"), str) or auth.get("status") not in {"PENDING", "AUTHORIZED"}:
        invalid.append("authorization.status deve ser PENDING ou AUTHORIZED")
    return invalid, blockers


def _v16_operational_checks(manifest: dict[str, Any]) -> tuple[list[str], list[str]]:
    """Check whether known tool routes, references, and an approved ASL can support a call."""
    blockers: list[str] = []
    not_verifiable: list[str] = []
    asl = manifest.get("asl", {})
    if not isinstance(asl, dict) or asl.get("status") != "APPROVED":
        blockers.append("ASL ainda não foi aprovado pelo autor")
    else:
        approval = asl.get("approval", {})
        if (not isinstance(asl.get("profile_id"), str) or not asl.get("profile_id")
                or not isinstance(asl.get("version"), str) or not asl.get("version")
                or not isinstance(asl.get("sha256"), str)
                or not re.fullmatch(r"[0-9A-Fa-f]{64}", asl.get("sha256", ""))
                or asl.get("sha256", "").upper() != canonical_json_hash(asl_profile_payload(asl))):
            blockers.append("ASL aprovado requer profile_id, versão e hash SHA-256")
        if (not isinstance(approval, dict) or approval.get("status") != "AUTHOR_APPROVED"
                or not approval.get("evidence")):
            blockers.append("ASL aprovado sem evidência explícita de aprovação autoral")
        controls = asl.get("controls", {})
        if not isinstance(controls, dict) or any(not isinstance(controls.get(key), str)
                                                 or not controls[key].strip()
                                                 for key in ASL_CONTROL_DOMAINS):
            blockers.append("ASL aprovado tem domínio de estilo sem definição")
        style_ids = asl.get("style_reference_ids", [])
        raw_refs = manifest.get("references", [])
        if not isinstance(raw_refs, list):
            raw_refs = []
        refs = {ref.get("id"): ref for ref in raw_refs
                if isinstance(ref, dict) and isinstance(ref.get("id"), str)}
        if (not isinstance(style_ids, list) or not style_ids
                or any(not isinstance(ref_id, str) for ref_id in style_ids)):
            blockers.append("ASL aprovado requer referências visuais próprias")
        else:
            for ref_id in style_ids:
                ref = refs.get(ref_id)
                if (not ref or ref.get("purpose") != "STYLE" or ref.get("character_id") is not None
                        or ref.get("active") is not True or ref.get("selected") is not True
                        or ref.get("essential") is not True or ref.get("deliverability") != "AVAILABLE"):
                    blockers.append(f"referência ASL inválida ou associada a personagem: {ref_id}")

    tool = manifest.get("tool", {})
    route = tool.get("reference_route") if isinstance(tool, dict) else None
    if not isinstance(route, dict) or route.get("status") != "SUPPORTED":
        blockers.append("rota de anexação de referências não comprovada para a ferramenta/modo atuais")
    elif (not route.get("route_id") or not route.get("mode")
          or not isinstance(route.get("evidence"), dict)
          or not route["evidence"].get("source") or not route["evidence"].get("observed_at")):
        blockers.append("rota de anexação marcada SUPPORTED sem evidência rastreável")
    elif not isinstance(tool, dict) or route.get("mode") != tool.get("mode"):
        blockers.append("rota de anexação não corresponde ao modo atual da ferramenta")

    route_id = route.get("route_id") if isinstance(route, dict) else None
    request = manifest.get("request", {})
    transmission = request.get("transmission", {}) if isinstance(request, dict) else {}
    if isinstance(transmission, dict) and transmission.get("status") == "TRANSMITTED":
        raw_refs = manifest.get("references", [])
        if not isinstance(raw_refs, list):
            raw_refs = []
        actual_ids = sorted(ref.get("id") for ref in raw_refs
                            if isinstance(ref, dict) and isinstance(ref.get("id"), str)
                            and isinstance(ref.get("delivery"), dict)
                            and ref["delivery"].get("transmitted_status") == "TRANSMITTED")
        declared_ids = transmission.get("reference_ids", [])
        if (not isinstance(declared_ids, list) or any(not isinstance(ref_id, str) for ref_id in declared_ids)
                or sorted(declared_ids) != actual_ids):
            blockers.append("registro da chamada omite ou inventa referências efetivamente transmitidas")
        for ref in raw_refs:
            if not isinstance(ref, dict) or not ref.get("essential") or not ref.get("selected", True):
                continue
            delivery = ref.get("delivery", {})
            if not isinstance(delivery, dict) or delivery.get("attached_status") != "ATTACHED":
                blockers.append(f"referência essencial {ref.get('id', '?')} foi preparada, mas não anexada à chamada")
            elif delivery.get("transmitted_status") != "TRANSMITTED":
                blockers.append(f"referência essencial {ref.get('id', '?')} não foi registrada como transmitida")
    raw_refs = manifest.get("references", [])
    if not isinstance(raw_refs, list):
        raw_refs = []
    for ref in raw_refs:
        if not isinstance(ref, dict) or not ref.get("essential") or not ref.get("selected", True):
            continue
        ref_id = ref.get("id", "?")
        if ref.get("deliverability") != "AVAILABLE":
            blockers.append(f"referência essencial {ref_id} sem rota de entrega disponível")
        delivery = ref.get("delivery")
        if not isinstance(delivery, dict) or delivery.get("route_id") != route_id:
            blockers.append(f"referência essencial {ref_id} sem rota de entrega vinculada")
        elif delivery.get("prepared_status") != "PREPARED":
            blockers.append(f"referência essencial {ref_id} não está marcada como preparada")

    auth = manifest.get("authorization", {})
    page = manifest.get("page_number")
    if isinstance(auth, dict) and auth.get("status") == "AUTHORIZED":
        scope = auth.get("scope_pages")
        if (not auth.get("authorized_by") or not auth.get("evidence")
                or not isinstance(scope, list) or page not in scope):
            blockers.append("autorização não comprova autor, evidência e inclusão desta página no escopo")
    return blockers, not_verifiable


def _attach_readiness(result: dict[str, Any], manifest: Any, *, legacy: bool = False) -> dict[str, Any]:
    structural_blockers = list(result.get("invalid", [])) + list(result.get("blockers", []))
    structural_ready = not structural_blockers
    if legacy:
        result["readiness"] = {
            "STRUCTURAL_READY": {"status": "READY" if structural_ready else "BLOCKED",
                                 "blockers": sorted(set(structural_blockers))},
            "OPERATIONAL_READY": {"status": "NOT_EVALUATED_LEGACY", "blockers": []},
            "PAGE_READY": {"status": "BLOCKED_LEGACY", "blockers": ["manifesto histórico não libera geração"]},
        }
        result["STRUCTURAL_READY"] = structural_ready
        result["OPERATIONAL_READY"] = False
        result["PAGE_READY"] = False
        result["status"] = "VALIDADO_HISTORICO" if structural_ready else "BLOQUEADO"
        return result
    if not structural_ready or not isinstance(manifest, dict) or manifest.get("protocol_version") != PROTOCOL_VERSION:
        result["readiness"] = {
            "STRUCTURAL_READY": {"status": "BLOCKED", "blockers": sorted(set(structural_blockers))},
            "OPERATIONAL_READY": {"status": "NOT_EVALUATED", "blockers": []},
            "PAGE_READY": {"status": "BLOCKED", "blockers": ["estrutura inválida"]},
        }
        result["STRUCTURAL_READY"] = False
        result["OPERATIONAL_READY"] = False
        result["PAGE_READY"] = False
        result["status"] = "BLOCKED_STRUCTURAL"
        return result

    op_blockers, op_unverified = _v16_operational_checks(manifest)
    op_blockers.extend(result.get("operational_blockers", []))
    result["not_verifiable"] = sorted(set(result.get("not_verifiable", []) + op_unverified))
    operational_ready = not op_blockers
    auth = manifest.get("authorization", {})
    authorized = isinstance(auth, dict) and auth.get("status") == "AUTHORIZED"
    page_ready = structural_ready and operational_ready and authorized
    page_blockers = [] if page_ready else (op_blockers[:] if not operational_ready else ["autorização do autor ainda pendente"])
    result["readiness"] = {
        "STRUCTURAL_READY": {"status": "READY", "blockers": []},
        "OPERATIONAL_READY": {"status": "READY" if operational_ready else "BLOCKED",
                              "blockers": sorted(set(op_blockers))},
        "PAGE_READY": {"status": "READY" if page_ready else "BLOCKED",
                       "blockers": sorted(set(page_blockers))},
    }
    result["STRUCTURAL_READY"] = structural_ready
    result["OPERATIONAL_READY"] = operational_ready
    result["PAGE_READY"] = page_ready
    result["operational_blockers"] = sorted(set(op_blockers))
    result["status"] = ("PAGE_READY" if page_ready else "BLOCKED_OPERATIONAL" if not operational_ready
                        else "WAITING_AUTHOR_AUTHORIZATION")
    return result

def _transition_for(transitions: list[dict[str, Any]], *, character_id: str, field: str,
                    before: Any, after: Any, base_dir: Path, object_id: str | None = None) -> bool:
    for event in transitions:
        if not isinstance(event, dict):
            continue
        if object_id is None:
            if event.get("character_id") != character_id or event.get("field") != field:
                continue
        elif event.get("object_id") != object_id or event.get("field") != field:
            continue
        if event.get("from") != before or event.get("to") != after:
            continue
        if not event.get("authorized_by") or not event.get("event_id"):
            continue
        if _file_problem(base_dir, event.get("source_path")) is None:
            return True
    return False

def validate_manifest(manifest: Any, base_dir: Path, expected_fingerprint: str | None = None,
                      compat_v14: bool = False, compat_v15: bool = False) -> dict[str, Any]:
    """Validate v1.6 for generation readiness, or inspect an explicitly compatible historical manifest."""
    base_dir = Path(base_dir)
    invalid: list[str] = []
    blockers: list[str] = []
    not_verifiable: list[str] = []
    operational_blockers: list[str] = []
    if not isinstance(manifest, dict):
        return _attach_readiness({"status": "BLOQUEADO", "invalid": ["raiz JSON deve ser objeto"], "blockers": [],
                                  "not_verifiable": [], "fingerprint": None}, manifest)
    required = ("protocol_version", "chapter", "page_number", "storyboard", "panel_count",
                "roster", "characters", "profiles", "references", "panels", "request", "tool")
    for key in required:
        if key not in manifest:
            invalid.append(f"campo obrigatório ausente: {key}")
    if invalid:
        return _attach_readiness({"status": "BLOQUEADO", "invalid": invalid, "blockers": [], "not_verifiable": [],
                                  "fingerprint": manifest_fingerprint(manifest)}, manifest,
                                 legacy=bool(isinstance(manifest, dict) and (
                                     (compat_v14 and manifest.get("protocol_version") == "1.4")
                                     or (compat_v15 and manifest.get("protocol_version") == "1.5"))))
    source_version = manifest.get("protocol_version")
    is_legacy = (compat_v14 and source_version == "1.4") or (compat_v15 and source_version == "1.5")
    if source_version != PROTOCOL_VERSION and not is_legacy:
        invalid.append(f"manifesto deve usar protocolo {PROTOCOL_VERSION}; use a rota explícita de compatibilidade para leitura histórica")
    chapter = manifest.get("chapter")
    if not isinstance(chapter, dict) or not chapter.get("id") or not chapter.get("number") or not chapter.get("season"):
        invalid.append("capítulo requer id, season e number")
    page_number = manifest.get("page_number")
    if not isinstance(page_number, int) or isinstance(page_number, bool) or page_number < 1:
        invalid.append("page_number deve ser inteiro positivo")
        page_number = 0
    storyboard = manifest.get("storyboard")
    if not isinstance(storyboard, dict):
        invalid.append("storyboard deve ser objeto")
        storyboard = {}
    if not storyboard.get("id") or not storyboard.get("path"):
        invalid.append("storyboard requer id e caminho")
    else:
        problem = _file_problem(base_dir, storyboard.get("path"))
        if problem:
            blockers.append("storyboard: " + problem)
    if storyboard.get("status") != "APPROVED":
        blockers.append("storyboard não está marcado como APPROVED")

    declared_panels = manifest.get("panel_count")
    panels = manifest.get("panels")
    if not isinstance(panels, list):
        invalid.append("panels deve ser lista")
        panels = []
    if not isinstance(declared_panels, int) or isinstance(declared_panels, bool) or not 1 <= declared_panels <= 9:
        blockers.append("quantidade de painéis deve estar entre 1 e 9")
    elif declared_panels != len(panels):
        blockers.append(f"panel_count={declared_panels}, mas há {len(panels)} painéis registrados")

    characters = manifest.get("characters")
    if not isinstance(characters, list):
        invalid.append("characters deve ser lista")
        characters = []
    char_by_id: dict[str, dict[str, Any]] = {}
    for character in characters:
        if (not isinstance(character, dict) or not isinstance(character.get("id"), str)
                or not character["id"].strip() or not isinstance(character.get("name"), str)
                or not character["name"].strip()):
            invalid.append("cada personagem requer id e name")
            continue
        cid = character["id"]
        if cid in char_by_id:
            blockers.append(f"identificador de personagem duplicado: {cid}")
        char_by_id[cid] = character
    roster = manifest.get("roster")
    if not isinstance(roster, list) or not roster:
        invalid.append("roster global não pode estar vazio")
        roster = []
    if any(not isinstance(cid, str) or not cid.strip() for cid in roster):
        invalid.append("cada ID do roster deve ser texto não vazio")
    string_roster = [cid for cid in roster if isinstance(cid, str)]
    if len(string_roster) != len(set(string_roster)):
        blockers.append("roster contém IDs duplicados")
    for cid in roster:
        if not isinstance(cid, str) or not cid.strip():
            continue
        if cid not in char_by_id:
            blockers.append(f"personagem do roster sem registro inequívoco: {cid}")

    profiles = manifest.get("profiles")
    if not isinstance(profiles, list):
        invalid.append("profiles deve ser lista")
        profiles = []
    profile_by_id: dict[str, dict[str, Any]] = {}
    for profile in profiles:
        if (not isinstance(profile, dict) or not isinstance(profile.get("id"), str)
                or not profile["id"].strip() or not isinstance(profile.get("character_id"), str)
                or not profile["character_id"].strip()):
            invalid.append("cada perfil requer id e character_id")
            continue
        pid = profile["id"]
        if pid in profile_by_id:
            blockers.append(f"ID de perfil duplicado: {pid}")
        profile_by_id[pid] = profile
        if profile.get("character_id") not in char_by_id:
            blockers.append(f"perfil {pid} aponta para personagem desconhecido")
        anchors = profile.get("anchors")
        if not isinstance(anchors, list) or not anchors:
            blockers.append(f"perfil {pid} não tem âncoras discriminativas")
            anchors = []
        sources = profile.get("sources")
        if not isinstance(sources, list) or not sources:
            blockers.append(f"perfil {pid} não tem fontes")
            sources = []
        source_by_id: dict[str, dict[str, Any]] = {}
        for source in sources:
            if (not isinstance(source, dict) or not isinstance(source.get("id"), str)
                    or not source["id"].strip() or not source.get("path") or not source.get("kind")):
                blockers.append(f"fonte incompleta no perfil {pid}")
                continue
            if source["id"] in source_by_id:
                blockers.append(f"ID de fonte duplicado no perfil {pid}: {source['id']}")
            source_by_id[source["id"]] = source
            problem = _file_problem(base_dir, source.get("path"))
            if problem:
                blockers.append(f"perfil {pid}: {problem}")
        for anchor in anchors:
            if (not isinstance(anchor, dict) or not isinstance(anchor.get("id"), str)
                    or not anchor["id"].strip() or not isinstance(anchor.get("text"), str)
                    or not anchor["text"].strip()):
                blockers.append(f"âncora incompleta no perfil {pid}")
                continue
            source_id = anchor.get("source_id")
            source = source_by_id.get(source_id) if isinstance(source_id, str) else None
            if source is None:
                blockers.append(f"âncora {anchor.get('id')} no perfil {pid} sem fonte associada")
            elif source.get("kind") in ("PREVIOUS_PAGE", "STYLE", "COMPOSITION"):
                blockers.append(f"âncora {anchor.get('id')} deriva de fonte não canônica/identitária")
        valid_from, valid_to = profile.get("valid_from_page"), profile.get("valid_to_page")
        if not isinstance(valid_from, int) or valid_from < 1:
            blockers.append(f"perfil {pid} tem início de validade inválido")
        if valid_to is not None and (not isinstance(valid_to, int) or not isinstance(valid_from, int)
                                     or valid_to < valid_from):
            blockers.append(f"perfil {pid} tem fim de validade inválido")
        if not isinstance(profile.get("temporary_state", {}), dict):
            blockers.append(f"perfil {pid} tem temporary_state inválido")
    active_profiles: dict[str, dict[str, Any]] = {}
    profiles_for_resolution = [profile for profile in profiles if isinstance(profile, dict)]
    for cid in roster:
        if not isinstance(cid, str) or not cid.strip():
            continue
        profile = resolve_active_profile(profiles_for_resolution, cid, page_number)
        if profile is None:
            blockers.append(f"não há exatamente um perfil válido para {cid} na página {page_number}")
        elif profile.get("status") != "ACTIVE":
            blockers.append(f"perfil vigente de {cid} não está marcado ACTIVE")
        else:
            active_profiles[cid] = profile

    references = manifest.get("references")
    if not isinstance(references, list):
        invalid.append("references deve ser lista")
        references = []
    ref_by_id: dict[str, dict[str, Any]] = {}
    for ref in references:
        if not isinstance(ref, dict) or not isinstance(ref.get("id"), str) or not ref["id"].strip():
            invalid.append("cada referência requer id")
            continue
        rid = ref["id"]
        if rid in ref_by_id:
            blockers.append(f"ID de referência duplicado: {rid}")
        ref_by_id[rid] = ref
        purpose = ref.get("purpose")
        valid_purposes = ("IDENTITY", "OUTFIT", "FORM", "EQUIPMENT", "TEMPORARY_STATE",
                          "ENVIRONMENT", "STYLE", "COMPOSITION", "CONTINUITY")
        if purpose not in valid_purposes:
            blockers.append(f"finalidade ausente ou inválida na referência {rid}")
        cid = ref.get("character_id")
        char_purposes = ("IDENTITY", "OUTFIT", "FORM", "EQUIPMENT", "TEMPORARY_STATE")
        if purpose in char_purposes and (not isinstance(cid, str) or cid not in char_by_id):
            blockers.append(f"referência {rid} sem personagem associado")
        if purpose in ("STYLE", "COMPOSITION", "ENVIRONMENT") and cid is not None:
            blockers.append(f"referência {rid} de {purpose} não deve atuar como identidade de personagem")
        ref_profile_id = ref.get("profile_id")
        if ref_profile_id is not None and (not isinstance(ref_profile_id, str) or ref_profile_id not in profile_by_id):
            blockers.append(f"referência {rid} aponta para perfil inexistente")
        bound_profile = profile_by_id.get(ref_profile_id) if isinstance(ref_profile_id, str) else None
        if bound_profile and cid in char_by_id and bound_profile.get("character_id") != cid:
            blockers.append(f"referência {rid} está associada a perfil de outro personagem")
        if ref.get("selected") and not ref.get("active"):
            blockers.append(f"referência inativa selecionada: {rid}")
        problem = _file_problem(base_dir, ref.get("path"), image=True)
        if problem:
            blockers.append(f"referência {rid}: {problem}")
        else:
            path = _resolve(base_dir, ref.get("path"))
            expected_hash = ref.get("sha256")
            if not isinstance(expected_hash, str) or not re.fullmatch(r"[0-9A-Fa-f]{64}", expected_hash):
                blockers.append(f"referência {rid} sem SHA-256 esperado")
            elif path is not None and sha256_file(path) != expected_hash.upper():
                blockers.append(f"SHA-256 divergente na referência {rid}")
        history = ref.get("history", [])
        if not isinstance(history, list) or any(not isinstance(state, str) or state not in STATE_ORDER for state in history):
            blockers.append(f"histórico de estados inválido na referência {rid}")
            history = []
        if not isinstance(ref.get("status"), str) or ref.get("status") not in STATE_ORDER:
            blockers.append(f"estado inválido ou ausente na referência {rid}")
        if len(history) != len(set(history)):
            blockers.append(f"histórico de estados repetido na referência {rid}")
        order = [STATE_ORDER[state] for state in history]
        if order != sorted(order):
            blockers.append(f"estados fora de ordem na referência {rid}")
        if history and ref.get("status") != history[-1]:
            blockers.append(f"estado atual da referência {rid} diverge do último estado registrado")
        if ref.get("selected"):
            for stage in REQUIRED_STAGES:
                if stage not in history:
                    blockers.append(f"referência selecionada {rid} não comprova {stage}")
        if ref.get("essential") and "PREPARADA PARA ENVIO" not in history:
            blockers.append(f"referência essencial {rid} não está preparada para envio")
        if ref.get("status") == "ACEITA PELA FERRAMENTA":
            if "ACEITA PELA FERRAMENTA" not in history or not ref.get("acceptance_evidence"):
                blockers.append(f"aceitação da referência {rid} sem evidência")
        if ref.get("status") == "ENVIADA" and not ref.get("send_evidence"):
            blockers.append(f"envio da referência {rid} sem evidência observável")
        if ref.get("status") == "VALIDADA NO RESULTADO":
            validation = ref.get("result_validation")
            if (not isinstance(validation, dict) or validation.get("status") != "PASS"
                    or not validation.get("evidence")):
                blockers.append(f"validação da referência {rid} no resultado sem evidência")
        if ref.get("status") == "NÃO VERIFICÁVEL" and not ref.get("acceptance_evidence"):
            not_verifiable.append(f"aceitação da ferramenta para {rid} não verificável; nenhum recibo foi presumido")
        if ref.get("deliverability") == "NOT_AVAILABLE" and ref.get("essential"):
            if source_version == PROTOCOL_VERSION:
                operational_blockers.append(f"referência essencial {rid} não pode ser fornecida")
            else:
                blockers.append(f"referência essencial {rid} não pode ser fornecida")
        if ref.get("deliverability") == "UNKNOWN":
            not_verifiable.append(f"capacidade de fornecer a referência {rid} não confirmada")
        if purpose in char_purposes and cid in char_by_id:
            inspection = ref.get("inspection", {})
            if not isinstance(inspection, dict) or inspection.get("status") != "PASS":
                blockers.append(f"referência {rid} carece de inspeção semântica aprovada")
            elif inspection.get("visual_subject_id") != cid:
                blockers.append(f"conteúdo visual inspecionado de {rid} não corresponde a {cid}")
            elif not inspection.get("evidence"):
                blockers.append(f"inspeção de {rid} não tem evidência textual")

    for cid, profile in active_profiles.items():
        bound = [ref for ref in ref_by_id.values() if ref.get("character_id") == cid
                 and ref.get("profile_id") == profile.get("id") and ref.get("active")
                 and ref.get("selected") and ref.get("essential")
                 and ref.get("purpose") in ("IDENTITY", "OUTFIT", "FORM")
                 and "PREPARADA PARA ENVIO" in ref.get("history", [])]
        if not bound:
            blockers.append(f"{cid} não tem referência essencial ativa e preparada ligada ao perfil {profile.get('id')}")

    panels_by_id: dict[str, dict[str, Any]] = {}
    state_by_thread: dict[tuple[str, str], dict[str, Any]] = {}
    objects_by_thread: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    request_obj = manifest.get("request") if isinstance(manifest.get("request"), dict) else {}
    blocks = request_obj.get("character_blocks", [])
    block_by_key: dict[tuple[str, str], dict[str, Any]] = {}
    if not isinstance(blocks, list):
        invalid.append("request.character_blocks deve ser lista")
        blocks = []
    for block in blocks:
        if (not isinstance(block, dict) or not isinstance(block.get("panel_id"), str)
                or not isinstance(block.get("character_id"), str)):
            blockers.append("bloco de prompt por personagem incompleto")
            continue
        key = (block["panel_id"], block["character_id"])
        if key in block_by_key:
            blockers.append(f"bloco de prompt duplicado para {key}")
        block_by_key[key] = block

    for panel in panels:
        if not isinstance(panel, dict) or not isinstance(panel.get("id"), str) or not panel["id"].strip():
            blockers.append("painel sem ID")
            continue
        panel_id = panel["id"]
        if panel_id in panels_by_id:
            blockers.append(f"ID de painel duplicado: {panel_id}")
        panels_by_id[panel_id] = panel
        cast = panel.get("cast")
        if not isinstance(cast, list):
            blockers.append(f"{panel_id}: elenco do painel ausente")
            cast = []
        timeline = str(panel.get("timeline_id", "main"))
        transitions = panel.get("transitions", [])
        if not isinstance(transitions, list):
            blockers.append(f"{panel_id}: transitions deve ser lista")
            transitions = []
        seen_cast: set[str] = set()
        for member in cast:
            if (not isinstance(member, dict) or not isinstance(member.get("character_id"), str)
                    or not member["character_id"].strip()):
                blockers.append(f"{panel_id}: membro do elenco sem character_id")
                continue
            cid = member["character_id"]
            if cid in seen_cast:
                blockers.append(f"{panel_id}: personagem duplicado no elenco: {cid}")
            seen_cast.add(cid)
            if cid not in roster:
                blockers.append(f"{panel_id}: {cid} não consta no elenco global")
            profile = active_profiles.get(cid)
            if profile is None:
                continue
            profile_temp = profile.get("temporary_state", {})
            if not isinstance(profile_temp, dict):
                profile_temp = {}
            member_temp = member.get("temporary_state", {})
            if not isinstance(member_temp, dict):
                blockers.append(f"{panel_id}: temporary_state inválido para {cid}")
                member_temp = {}
            if member.get("profile_id") != profile.get("id"):
                blockers.append(f"{panel_id}: perfil de {cid} diverge do perfil ativo")
            for field in ("form", "outfit_id", "hairstyle_id"):
                if not member.get(field):
                    blockers.append(f"{panel_id}: {cid} sem {field}")
            ref_ids = member.get("reference_ids", [])
            if not isinstance(ref_ids, list) or not ref_ids or any(not isinstance(rid, str) for rid in ref_ids):
                blockers.append(f"{panel_id}: {cid} sem referência associada")
                ref_ids = []
            for rid in ref_ids:
                ref = ref_by_id.get(rid)
                if ref is None:
                    blockers.append(f"{panel_id}: referência inexistente {rid}")
                elif ref.get("character_id") != cid or ref.get("profile_id") != profile.get("id"):
                    blockers.append(f"{panel_id}: referência {rid} não está ligada a {cid}/{profile.get('id')}")
                elif not ref.get("active") or not ref.get("selected"):
                    blockers.append(f"{panel_id}: referência {rid} inativa ou não selecionada")
            if not member.get("position") or not member.get("action") or not member.get("expression"):
                blockers.append(f"{panel_id}: posição, ação e expressão obrigatórias para {cid}")

            state_key = (cid, timeline)
            if state_key not in state_by_thread:
                state_by_thread[state_key] = {
                    "form": profile.get("form"),
                    "outfit_id": profile.get("outfit_id"),
                    "hairstyle_id": profile.get("hairstyle_id"),
                    **{f"temporary.{k}": v for k, v in profile_temp.items()},
                }
            current = state_by_thread[state_key]
            observed = {
                "form": member.get("form"), "outfit_id": member.get("outfit_id"),
                "hairstyle_id": member.get("hairstyle_id"),
                **{f"temporary.{k}": v for k, v in member_temp.items()},
            }
            for field, value in observed.items():
                if current.get(field) == value:
                    continue
                if _transition_for(transitions, character_id=cid, field=field,
                                   before=current.get(field), after=value, base_dir=base_dir):
                    current[field] = value
                else:
                    blockers.append(f"{panel_id}: mudança não autorizada de {cid}.{field}: {current.get(field)} → {value}")

            profile_anchors = {anchor.get("id"): anchor for anchor in profile.get("anchors", [])
                               if isinstance(anchor, dict) and anchor.get("id")}
            occluded = member.get("occluded_anchor_ids", [])
            if not isinstance(occluded, list) or any(not isinstance(aid, str) for aid in occluded):
                blockers.append(f"{panel_id}: lista de âncoras ocultas inválida para {cid}")
                occluded = []
            if occluded and not member.get("occlusion_reason"):
                blockers.append(f"{panel_id}: âncora oculta de {cid} sem justificativa de câmera")
            raw_prompt_ids = member.get("prompt_anchor_ids", [])
            if not isinstance(raw_prompt_ids, list) or any(not isinstance(aid, str) for aid in raw_prompt_ids):
                blockers.append(f"{panel_id}: IDs de âncoras do prompt inválidos para {cid}")
                raw_prompt_ids = []
            prompt_ids = set(raw_prompt_ids)
            block = block_by_key.get((panel_id, cid))
            if block is None:
                blockers.append(f"{panel_id}: bloco de prompt individual ausente para {cid}")
                block_text = ""
            else:
                block_text = block.get("text", "")
                if not block_text or block_text not in request_obj.get("prepared_text", ""):
                    blockers.append(f"{panel_id}: bloco de {cid} não corresponde ao pedido preparado")
                block_anchor_ids = block.get("anchor_ids", [])
                if (not isinstance(block_anchor_ids, list)
                        or any(not isinstance(aid, str) for aid in block_anchor_ids)
                        or set(block_anchor_ids) != prompt_ids):
                    blockers.append(f"{panel_id}: IDs de âncoras do prompt divergem para {cid}")
            for aid, anchor in profile_anchors.items():
                if aid in occluded:
                    continue
                if aid not in prompt_ids:
                    blockers.append(f"{panel_id}: âncora discriminativa {aid} de {cid} omitida do pedido")
                elif anchor.get("text", "").casefold() not in str(block_text).casefold():
                    blockers.append(f"{panel_id}: texto da âncora {aid} de {cid} não aparece no bloco individual")
            for rid in ref_ids:
                ref = ref_by_id.get(rid)
                if ref and ref.get("purpose") in ("STYLE", "COMPOSITION", "ENVIRONMENT") and ref.get("character_id") == cid:
                    blockers.append(f"{panel_id}: referência de estilo/composição associada à identidade de {cid}")

        objects = panel.get("objects", [])
        if not isinstance(objects, list):
            blockers.append(f"{panel_id}: objects deve ser lista")
            objects = []
        object_map = objects_by_thread.setdefault((timeline, "objects"), {})
        seen_objects: set[str] = set()
        for obj in objects:
            if not isinstance(obj, dict) or not isinstance(obj.get("id"), str) or not obj["id"].strip():
                blockers.append(f"{panel_id}: objeto sem ID")
                continue
            oid = obj["id"]
            if oid in seen_objects:
                blockers.append(f"{panel_id}: objeto duplicado: {oid}")
            seen_objects.add(oid)
            if not obj.get("state") or not obj.get("location"):
                blockers.append(f"{panel_id}: estado/localização ausente para objeto {oid}")
            if obj.get("owner_id") is not None and (
                    not isinstance(obj.get("owner_id"), str) or obj.get("owner_id") not in char_by_id):
                blockers.append(f"{panel_id}: proprietário inexistente para {oid}")
            previous = object_map.get(oid)
            if previous:
                for field in ("owner_id", "state", "location"):
                    before, after = previous.get(field), obj.get(field)
                    if before == after:
                        continue
                    if not _transition_for(transitions, character_id="", field=field, before=before, after=after,
                                           base_dir=base_dir, object_id=oid):
                        blockers.append(f"{panel_id}: transição não autorizada do objeto {oid}.{field}")
            object_map[oid] = obj

    for (panel_id, cid), block in block_by_key.items():
        if panel_id not in panels_by_id:
            blockers.append(f"bloco de prompt aponta para painel inexistente: {panel_id}")
        elif cid not in {member.get("character_id") for member in panels_by_id[panel_id].get("cast", [])
                         if isinstance(member, dict)}:
            blockers.append(f"bloco de prompt de {cid} sem personagem correspondente no painel {panel_id}")

    request = manifest.get("request")
    if not isinstance(request, dict):
        invalid.append("request deve ser objeto")
        request = {}
    prepared_text = request.get("prepared_text")
    if not isinstance(prepared_text, str) or not prepared_text.strip():
        blockers.append("pedido preparado vazio")
    elif request.get("prepared_sha256") != sha256_bytes(prepared_text.encode("utf-8")):
        blockers.append("hash do pedido preparado diverge do conteúdo atual; refaça a pré-validação")
    transmitted_text = request.get("transmitted_text")
    if transmitted_text is not None:
        if not isinstance(transmitted_text, str) or request.get("transmitted_sha256") != sha256_bytes(transmitted_text.encode("utf-8")):
            blockers.append("hash do pedido transmitido ausente ou divergente")
        elif transmitted_text != prepared_text:
            blockers.append("pedido transmitido diverge do pedido preparado; refaça o gate com o texto efetivo")
    elif request.get("transmitted_sha256"):
        blockers.append("hash transmitido informado sem texto transmitido")

    tool = manifest.get("tool")
    if not isinstance(tool, dict):
        invalid.append("tool deve ser objeto")
        tool = {}
    if tool.get("reference_limit") is None:
        not_verifiable.append("limite técnico de referências simultâneas não confirmado")
    if tool.get("api_gate_supported") is not True:
        not_verifiable.append("bloqueio técnico da chamada de imagem não comprovado; usar gate operacional")

    candidates = manifest.get("candidates", [])
    if isinstance(candidates, list):
        final_id = manifest.get("final_candidate_id")
        for candidate in candidates:
            if not isinstance(candidate, dict) or not candidate.get("id"):
                blockers.append("candidata sem ID")
            elif candidate.get("status") == "REJECTED" and (candidate.get("canonical") or candidate.get("id") == final_id):
                blockers.append(f"candidata rejeitada promovida indevidamente: {candidate['id']}")
    else:
        invalid.append("candidates deve ser lista")

    correction = manifest.get("correction_plan")
    if correction is not None:
        if (not isinstance(correction, dict)
                or not isinstance(correction.get("target_character_id"), str)
                or not correction["target_character_id"].strip()
                or not correction.get("panel_ids")):
            blockers.append("plano de correção requer personagem e painel-alvo")
        else:
            target = correction.get("target_character_id")
            panel_ids = correction.get("panel_ids")
            if target not in char_by_id:
                blockers.append(f"personagem-alvo da correção não existe: {target}")
            if not isinstance(panel_ids, list) or not panel_ids:
                blockers.append("plano de correção requer lista não vazia de painéis")
                panel_ids = []
            elif any(not isinstance(panel_id, str) for panel_id in panel_ids):
                blockers.append("IDs de painel no plano de correção devem ser texto")
                panel_ids = [panel_id for panel_id in panel_ids if isinstance(panel_id, str)]
            target_seen = False
            method = correction.get("method")
            for panel_id in panel_ids:
                panel = panels_by_id.get(panel_id)
                if panel is None:
                    blockers.append(f"painel inexistente no plano de correção: {panel_id}")
                    continue
                panel_cast = panel.get("cast", [])
                if not isinstance(panel_cast, list):
                    blockers.append(f"{panel_id}: elenco inválido no plano de correção")
                    panel_cast = []
                cast_ids = {member.get("character_id") for member in panel_cast
                            if isinstance(member, dict) and isinstance(member.get("character_id"), str)}
                if target in cast_ids:
                    target_seen = True
                elif method == "LOCAL_EDIT":
                    blockers.append(f"personagem-alvo {target} não aparece no painel {panel_id}")
            protected = correction.get("protected_character_ids", [])
            if not isinstance(protected, list):
                blockers.append("protected_character_ids deve ser uma lista")
                protected = []
            elif any(not isinstance(cid, str) for cid in protected):
                blockers.append("IDs de personagens protegidos devem ser texto")
                protected = [cid for cid in protected if isinstance(cid, str)]
            for cid in protected:
                if cid not in char_by_id:
                    blockers.append(f"personagem protegido inexistente: {cid}")
            if method == "FULL_PAGE_REGENERATION":
                if set(panel_ids) != set(panels_by_id):
                    blockers.append("correção de página inteira deve listar todos os painéis da página")
                if not target_seen:
                    blockers.append(f"personagem-alvo {target} não aparece nos painéis informados")
                all_page_cast = set()
                for page_panel in panels_by_id.values():
                    page_cast = page_panel.get("cast", [])
                    if isinstance(page_cast, list):
                        all_page_cast.update(
                            member.get("character_id") for member in page_cast
                            if isinstance(member, dict) and isinstance(member.get("character_id"), str)
                        )
                required_protected = all_page_cast - ({target} if target in char_by_id else set())
                missing_protected = required_protected - set(protected)
                if missing_protected:
                    blockers.append("correção de página inteira não protege todos os outros personagens: "
                                    + ", ".join(sorted(missing_protected)))
                if correction.get("revalidate_all") is not True:
                    blockers.append("correção de página inteira exige revalidar todos os elementos")
            elif method == "LOCAL_EDIT":
                if correction.get("capability_confirmed") is not True:
                    not_verifiable.append("edição localizada não confirmada; não a apresentar como capacidade garantida")
            else:
                blockers.append("método de correção desconhecido")

    fingerprint = manifest_fingerprint(manifest)
    if source_version == PROTOCOL_VERSION:
        v16_invalid, v16_blockers = _v16_structural_checks(manifest)
        invalid.extend(v16_invalid)
        blockers.extend(v16_blockers)
    if expected_fingerprint and expected_fingerprint.upper() != fingerprint:
        blockers.append("conteúdo mudou após o fingerprint registrado; registre nova pré-validação")
    result = {
        "status": "BLOQUEADO" if invalid or blockers else "PRONTO",
        "invalid": invalid,
        "blockers": sorted(set(blockers)),
        "not_verifiable": sorted(set(not_verifiable)),
        "fingerprint": fingerprint,
        "policy_version": PROTOCOL_VERSION,
        "source_protocol_version": source_version,
        "compatibility": (f"v{source_version} interpretado em modo histórico; geração bloqueada"
                          if is_legacy else None),
    }
    if source_version == PROTOCOL_VERSION:
        result["operational_blockers"] = sorted(set(operational_blockers))
        return _attach_readiness(result, manifest)
    if is_legacy:
        return _attach_readiness(result, manifest, legacy=True)
    return _attach_readiness(result, manifest)

def validate_visual_review(manifest: Any) -> dict[str, Any]:
    """Check post-generation VIV coverage and recorded decisions, not image pixels."""
    invalid: list[str] = []
    blockers: list[str] = []
    not_verifiable: list[str] = []
    if not isinstance(manifest, dict) or not isinstance(manifest.get("panels"), list):
        return {"status": "BLOQUEADO", "invalid": ["manifesto/panels inválidos"],
                "blockers": [], "not_verifiable": []}
    if not manifest["panels"]:
        invalid.append("painéis ausentes para VIV")
    expected_pairs: set[tuple[str, str]] = set()
    for panel in manifest["panels"]:
        if not isinstance(panel, dict) or not panel.get("id"):
            blockers.append("painel sem ID para VIV")
            continue
        if "cast" not in panel:
            blockers.append(f"{panel['id']}: elenco ausente para VIV")
            continue
        cast = panel["cast"]
        if not isinstance(cast, list):
            blockers.append(f"{panel['id']}: elenco inválido para VIV")
            continue
        for member in cast:
            if isinstance(member, dict) and member.get("character_id"):
                expected_pairs.add((str(panel["id"]), str(member["character_id"])))
            else:
                blockers.append(f"{panel['id']}: personagem sem ID para VIV")
    reviews = manifest.get("visual_review")
    if not isinstance(reviews, list):
        invalid.append("visual_review deve ser lista")
        reviews = []
    valid_severity = {"CRITICAL", "MAJOR", "MINOR", "ART_VARIATION", "INFO"}
    valid_results = {"PASS", "FAIL", "NOT_VERIFIABLE", "NOT_APPLICABLE", "ACCEPTABLE_VARIATION"}
    seen: set[tuple[str, str]] = set()
    for review in reviews:
        if not isinstance(review, dict) or not review.get("panel_id") or not review.get("character_id"):
            blockers.append("registro VIV requer panel_id e character_id")
            continue
        pair = (str(review["panel_id"]), str(review["character_id"]))
        if pair in seen:
            blockers.append(f"registro VIV duplicado: {pair[0]}/{pair[1]}")
        seen.add(pair)
        if pair not in expected_pairs:
            blockers.append(f"registro VIV sem personagem correspondente no painel: {pair[0]}/{pair[1]}")
        for field in ("expected", "observed", "evidence"):
            if not isinstance(review.get(field), str) or not review[field].strip():
                blockers.append(f"VIV {pair[0]}/{pair[1]} sem {field}")
        severity, result = review.get("severity"), review.get("result")
        if not isinstance(severity, str) or severity not in valid_severity:
            blockers.append(f"VIV {pair[0]}/{pair[1]} tem gravidade inválida")
        if not isinstance(result, str) or result not in valid_results:
            blockers.append(f"VIV {pair[0]}/{pair[1]} tem resultado inválido")
        elif result == "FAIL":
            category = str(review.get("category", "IDENTITY")).upper()
            impact = review.get("impact_material")
            identity_categories = {"IDENTITY", "CHARACTER_IDENTITY", "CANONICAL_IDENTITY", "OUTFIT", "CANONICAL_STATE"}
            if category in identity_categories:
                blockers.append(f"VIV {pair[0]}/{pair[1]} falhou em requisito canônico ({severity})")
            elif category in {"GEOMETRY", "COMPOSITION", "ARTISTIC_VARIATION"} and impact is False:
                # Informative in the record, never a reason to block the page.
                continue
            elif severity == "CRITICAL" or impact is True or (severity == "MAJOR" and impact is not False):
                blockers.append(f"VIV {pair[0]}/{pair[1]} falhou ({severity}; impacto material={impact})")
            else:
                continue
        elif result == "NOT_VERIFIABLE":
            not_verifiable.append(f"VIV {pair[0]}/{pair[1]} não verificável")
        elif result == "NOT_APPLICABLE" and not str(review.get("reason", "")).strip():
            blockers.append(f"VIV {pair[0]}/{pair[1]} NOT_APPLICABLE sem justificativa")
        elif result == "ACCEPTABLE_VARIATION":
            category = str(review.get("category", "")).upper()
            if category not in {"GEOMETRY", "COMPOSITION", "ARTISTIC_VARIATION"} or review.get("impact_material") is not False:
                blockers.append(f"VIV {pair[0]}/{pair[1]} variação aceitável sem categoria/impacto compatível")
    missing = expected_pairs - seen
    for panel_id, character_id in sorted(missing):
        blockers.append(f"VIV ausente para {panel_id}/{character_id}")
    status = "BLOQUEADO" if invalid or blockers else "NÃO VERIFICÁVEL" if not_verifiable else "PRONTO"
    return {"status": status, "invalid": invalid, "blockers": sorted(set(blockers)),
            "not_verifiable": sorted(set(not_verifiable))}


def validate_vil_review(manifest: Any) -> dict[str, Any]:
    """Validate explicit v1.6 VIL checks while treating documented occlusion as non-failure."""
    invalid: list[str] = []
    blockers: list[str] = []
    not_verifiable: list[str] = []
    panels = manifest.get("panels") if isinstance(manifest, dict) else None
    if not isinstance(panels, list):
        return {"status": "BLOCKED", "invalid": ["panels inválidos para VIL"],
                "blockers": [], "not_verifiable": []}
    expected_pairs = {
        (str(panel.get("id")), str(member.get("character_id")))
        for panel in panels if isinstance(panel, dict)
        for member in panel.get("cast", []) if isinstance(member, dict) and member.get("character_id")
    }
    reviews = manifest.get("vil_review")
    if not isinstance(reviews, list):
        return {"status": "BLOCKED", "invalid": ["vil_review deve ser lista"],
                "blockers": [], "not_verifiable": []}
    seen_pairs: set[tuple[str, str]] = set()
    valid_results = {"PASS", "FAIL", "NOT_VERIFIABLE", "NOT_APPLICABLE"}
    valid_visibility = {"VISIBLE", "OCCLUDED", "NOT_IN_FRAME", "NOT_APPLICABLE", "NOT_VERIFIABLE"}
    for review in reviews:
        if not isinstance(review, dict) or not review.get("panel_id") or not review.get("character_id"):
            invalid.append("registro VIL requer panel_id e character_id")
            continue
        pair = (str(review["panel_id"]), str(review["character_id"]))
        if pair in seen_pairs:
            invalid.append(f"registro VIL duplicado: {pair[0]}/{pair[1]}")
        seen_pairs.add(pair)
        if pair not in expected_pairs:
            blockers.append(f"VIL sem personagem previsto no painel: {pair[0]}/{pair[1]}")
        checks = review.get("checks")
        if not isinstance(checks, list):
            invalid.append(f"VIL {pair[0]}/{pair[1]} requer checks")
            continue
        by_category: dict[str, dict[str, Any]] = {}
        for check in checks:
            if not isinstance(check, dict):
                invalid.append(f"VIL {pair[0]}/{pair[1]} contém check inválido")
                continue
            category = str(check.get("category", "")).upper()
            if category not in VIL_REVIEW_CATEGORIES:
                invalid.append(f"VIL {pair[0]}/{pair[1]} tem categoria inválida: {category or '?'}")
                continue
            if category in by_category:
                invalid.append(f"VIL duplicado: {pair[0]}/{pair[1]}/{category}")
            by_category[category] = check
            for field in ("expected", "observed", "evidence"):
                if not isinstance(check.get(field), str) or not check[field].strip():
                    invalid.append(f"VIL {pair[0]}/{pair[1]}/{category} requer {field}")
            visibility, result = check.get("visibility"), check.get("result")
            if not isinstance(visibility, str) or visibility not in valid_visibility:
                invalid.append(f"VIL {pair[0]}/{pair[1]}/{category} tem visibility inválida")
            if not isinstance(result, str) or result not in valid_results:
                invalid.append(f"VIL {pair[0]}/{pair[1]}/{category} tem result inválido")
                continue
            if visibility in {"OCCLUDED", "NOT_IN_FRAME", "NOT_APPLICABLE"}:
                if result == "FAIL":
                    invalid.append(f"VIL {pair[0]}/{pair[1]}/{category}: item não visível não pode ser classificado FAIL")
                if result == "NOT_APPLICABLE" and not check.get("reason"):
                    invalid.append(f"VIL {pair[0]}/{pair[1]}/{category}: ocultação exige justificativa")
            if result == "FAIL":
                blockers.append(f"VIL {pair[0]}/{pair[1]}/{category} diverge do requisito visual esperado")
            elif result == "NOT_VERIFIABLE":
                not_verifiable.append(f"VIL {pair[0]}/{pair[1]}/{category} não verificável")
            elif result == "NOT_APPLICABLE" and not check.get("reason"):
                invalid.append(f"VIL {pair[0]}/{pair[1]}/{category} NOT_APPLICABLE requer reason")
        for category in VIL_REVIEW_CATEGORIES:
            if category not in by_category:
                invalid.append(f"VIL ausente: {pair[0]}/{pair[1]}/{category}")
    for pair in sorted(expected_pairs - seen_pairs):
        invalid.append(f"VIL ausente para painel/personagem {pair[0]}/{pair[1]}")
    status = "BLOCKED" if invalid or blockers else "NOT_VERIFIABLE" if not_verifiable else "READY"
    return {"status": status, "invalid": sorted(set(invalid)), "blockers": sorted(set(blockers)),
            "not_verifiable": sorted(set(not_verifiable))}


def validate_page_review(manifest: Any, page_review: Any | None = None) -> dict[str, Any]:
    """Validate page-level narrative/structure checks and treat non-material art variation as informational."""
    invalid: list[str] = []
    blockers: list[str] = []
    not_verifiable: list[str] = []
    informational: list[str] = []
    if not isinstance(manifest, dict):
        return {"status": "BLOQUEADO", "invalid": ["manifesto inválido"], "blockers": [],
                "not_verifiable": [], "informational": [], "acceptable_art_variations": 0}
    review = page_review if page_review is not None else manifest.get("page_review")
    if not isinstance(review, dict):
        return {"status": "BLOQUEADO", "invalid": ["page_review ausente ou inválido"], "blockers": [],
                "not_verifiable": [], "informational": [], "acceptable_art_variations": 0}
    if not isinstance(review.get("candidate_id"), str) or not review["candidate_id"].strip():
        invalid.append("page_review requer candidate_id")
    expected_count = review.get("panel_count_expected")
    observed_count = review.get("panel_count_observed")
    manifest_count = manifest.get("panel_count")
    if not isinstance(expected_count, int) or isinstance(expected_count, bool) or expected_count != manifest_count:
        blockers.append("page_review.panel_count_expected deve corresponder à contagem aprovada do manifesto")
    if not isinstance(observed_count, int) or isinstance(observed_count, bool):
        blockers.append("page_review.panel_count_observed deve ser inteiro conferido visualmente")
    elif observed_count != expected_count:
        blockers.append(f"quantidade observada de painéis ({observed_count}) diverge da solicitada ({expected_count})")

    checks = review.get("checks")
    if not isinstance(checks, list):
        invalid.append("page_review.checks deve ser lista")
        checks = []
    required_categories = {"READING_ORDER", "NARRATIVE", "DIALOGUE_LEGIBILITY", "CONTINUITY"}
    if manifest.get("protocol_version") == PROTOCOL_VERSION:
        required_categories |= {"PANEL_COUNT", "TEXT_FIDELITY", "CAST_PRESENCE", "ASL_RENDERING"}
    seen_categories: set[str] = set()
    acceptable_variations = 0
    valid_severity = {"CRITICAL", "MAJOR", "MINOR", "ART_VARIATION", "INFO"}
    valid_results = {"PASS", "FAIL", "NOT_VERIFIABLE", "NOT_APPLICABLE", "ACCEPTABLE_VARIATION"}
    for index, check in enumerate(checks, 1):
        if not isinstance(check, dict):
            invalid.append(f"page_review.checks[{index}] deve ser objeto")
            continue
        category = str(check.get("category", "")).upper()
        if not category:
            invalid.append(f"page_review.checks[{index}] requer category")
        else:
            seen_categories.add(category)
        for field in ("expected", "observed", "evidence"):
            if not isinstance(check.get(field), str) or not check[field].strip():
                invalid.append(f"page_review.checks[{index}] requer {field}")
        severity, result = check.get("severity"), check.get("result")
        impact = check.get("impact_material")
        if not isinstance(severity, str) or severity not in valid_severity:
            invalid.append(f"page_review.checks[{index}] tem severity inválida")
        if not isinstance(result, str) or result not in valid_results:
            invalid.append(f"page_review.checks[{index}] tem result inválido")
            continue
        if category == "GEOMETRY" and result == "FAIL" and not isinstance(impact, bool):
            invalid.append(f"page_review.checks[{index}] geometria divergente requer impact_material explícito")
            continue
        if result == "ACCEPTABLE_VARIATION":
            if category not in {"GEOMETRY", "COMPOSITION", "ARTISTIC_VARIATION"} or impact is not False:
                blockers.append(f"page_review.checks[{index}] variação aceitável afeta requisito essencial ou não é artística")
            else:
                acceptable_variations += 1
                informational.append(f"{category}: variação artística aceitável; sem impacto material")
        elif result == "FAIL":
            identity_categories = {"IDENTITY", "CHARACTER_IDENTITY", "CANONICAL_IDENTITY", "OUTFIT",
                                  "CANONICAL_STATE", "CAST_PRESENCE", "TEXT_FIDELITY", "READING_ORDER", "PANEL_COUNT"}
            if category == "GEOMETRY" and impact is False:
                informational.append("GEOMETRY: divergência apenas compositiva; sem consequência material")
                acceptable_variations += 1
            elif category in identity_categories:
                blockers.append(f"{category} falhou em requisito canônico ({severity})")
            elif severity == "CRITICAL" or impact is True or (severity == "MAJOR" and impact is not False):
                blockers.append(f"{category or 'CHECK'} falhou ({severity}; impacto material={impact})")
            else:
                informational.append(f"{category or 'CHECK'}: desvio não material ({severity})")
        elif result == "NOT_VERIFIABLE":
            not_verifiable.append(f"{category or 'CHECK'} não verificável")
        elif result == "NOT_APPLICABLE" and not str(check.get("reason", "")).strip():
            invalid.append(f"page_review.checks[{index}] NOT_APPLICABLE requer justificativa")
    for category in sorted(required_categories - seen_categories):
        invalid.append(f"page_review sem verificação obrigatória: {category}")
    status = "BLOQUEADO" if invalid or blockers else "NÃO VERIFICÁVEL" if not_verifiable else "PRONTO"
    return {"status": status, "invalid": sorted(set(invalid)), "blockers": sorted(set(blockers)),
            "not_verifiable": sorted(set(not_verifiable)), "informational": informational,
            "acceptable_art_variations": acceptable_variations}


def _is_image_generation(row: dict[str, Any]) -> bool:
    """Return true only when an image output is evidenced, not for a rejected tool call."""
    if row.get("image_generated") is True:
        return True
    rejected_candidates = row.get("rejected_candidates", 0)
    has_candidate = isinstance(rejected_candidates, int) and rejected_candidates > 0
    return bool(row.get("generation_called") and row.get("tool_rejected") is not True and (
        row.get("candidate_path") or has_candidate
        or row.get("outcome") in {"CANDIDATE_GENERATED", "REJECTED", "APPROVED", "APPROVED_TECHNICAL", "APPROVED_AUTHOR"}
    ))


def _retry_justification_is_valid(row: dict[str, Any]) -> bool:
    categories = row.get("regeneration_reason_categories", row.get("failure_categories"))
    category_set = {str(category).upper() for category in categories} if isinstance(categories, list) else set()
    if not category_set or category_set <= {"GEOMETRY", "PANEL_GEOMETRY", "PAGE_GEOMETRY", "PAGE_ASPECT_RATIO"}:
        return False
    justification = row.get("correction_justification")
    required = ("error", "severity", "impact", "hypothesis", "change", "protected_elements", "strategy_id")
    return bool(isinstance(justification, dict) and all(justification.get(key) for key in required)
                and isinstance(justification.get("severity"), str)
                and justification.get("severity") in {"CRITICAL", "MAJOR"}
                and justification.get("impact_material") is True)


def validate_attempt_history(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Check the three-call ceiling, required correction reasoning, and stop-after-approval rule."""
    blockers: list[str] = []
    informational: list[str] = []
    by_page: dict[str, list[dict[str, Any]]] = {}
    for row in records:
        if not isinstance(row, dict):
            continue
        if not _is_image_generation(row):
            continue
        if row.get("generation_called") is not True:
            blockers.append("imagem gerada registrada sem evidência de generation_called=true")
        page_id = str(row.get("page_id") or f"{row.get('chapter_id', '?')}/{row.get('page_number', '?')}")
        by_page.setdefault(page_id, []).append(row)
    justified_additional_calls = 0
    stop_required: list[str] = []
    geometry_only_calls = 0
    for page_id, calls in by_page.items():
        calls.sort(key=lambda row: row.get("attempt_number") if isinstance(row.get("attempt_number"), int) else 10**9)
        if len(calls) > MAX_GENERATION_CALLS_PER_PAGE:
            blockers.append(f"{page_id}: {len(calls)} chamadas excedem o limite operacional de {MAX_GENERATION_CALLS_PER_PAGE}")
        attempt_numbers = [row.get("attempt_number") for row in calls]
        if any(not isinstance(number, int) or isinstance(number, bool) for number in attempt_numbers):
            blockers.append(f"{page_id}: cada imagem gerada requer attempt_number inteiro")
        elif sorted(attempt_numbers) != list(range(1, len(calls) + 1)):
            blockers.append(f"{page_id}: numeração das gerações deve ser única e contínua a partir de 1")
        approved_attempts = [row.get("attempt_number") for row in calls if row.get("outcome") in
                             ("APPROVED", "APPROVED_TECHNICAL", "APPROVED_AUTHOR")]
        if approved_attempts and any(
                isinstance(row.get("attempt_number"), int) and row["attempt_number"] > min(approved_attempts)
                for row in calls):
            blockers.append(f"{page_id}: houve chamada adicional após uma candidata aprovada")
        seen_signatures: set[tuple[str, str]] = set()
        for row in calls:
            attempt = row.get("attempt_number")
            if not isinstance(attempt, int) or attempt <= 1:
                continue
            categories = row.get("regeneration_reason_categories", row.get("failure_categories"))
            categories = [str(category).upper() for category in categories] if isinstance(categories, list) else []
            category_set = set(categories)
            if category_set and category_set <= {"GEOMETRY", "PANEL_GEOMETRY", "PAGE_GEOMETRY", "PAGE_ASPECT_RATIO"}:
                geometry_only_calls += 1
                blockers.append(f"{page_id} tentativa {attempt}: regeneração exclusivamente geométrica é proibida")
            if not category_set:
                blockers.append(f"{page_id} tentativa {attempt}: motivo de correção não registrado")
            justification = row.get("correction_justification")
            required = ("error", "severity", "impact", "impact_material", "hypothesis", "change", "protected_elements", "strategy_id")
            if not isinstance(justification, dict) or any(
                    not justification.get(key) for key in required):
                blockers.append(f"{page_id} tentativa {attempt}: justificativa de correção incompleta")
            elif justification.get("impact_material") is not True:
                blockers.append(f"{page_id} tentativa {attempt}: tentativa adicional requer impacto material confirmado")
            elif not isinstance(justification.get("severity"), str) or justification.get("severity") not in {"CRITICAL", "MAJOR"}:
                blockers.append(f"{page_id} tentativa {attempt}: correção exige erro CRITICAL ou MAJOR")
            else:
                justified_additional_calls += 1
                signature = (str(justification.get("error_id", justification.get("error"))),
                             str(justification.get("strategy_id")))
                if signature in seen_signatures:
                    blockers.append(f"{page_id} tentativa {attempt}: repetiu a mesma estratégia após reincidência")
                seen_signatures.add(signature)
        if len(calls) >= MAX_GENERATION_CALLS_PER_PAGE and not any(
                row.get("outcome") in ("APPROVED", "APPROVED_TECHNICAL", "APPROVED_AUTHOR") for row in calls):
            if not any(row.get("outcome") == "STOP_AUTHOR_DECISION" for row in calls):
                stop_required.append(page_id)
                informational.append(f"{page_id}: limite atingido; interromper e apresentar bloqueio ao autor")
            blockers.append(f"{page_id}: três gerações sem aprovação; manter bloqueio até decisão do autor")
    return {"status": "BLOQUEADO" if blockers else "PRONTO", "blockers": sorted(set(blockers)),
            "informational": informational, "justified_additional_calls": justified_additional_calls,
            "geometry_only_regenerations": geometry_only_calls, "stop_required_pages": sorted(stop_required)}


def review_legacy_candidate(manifest: Any, manifest_path: Path, candidate_id: str,
                            overlay_path: Path | None = None) -> dict[str, Any]:
    """Assess an archived v1.4 candidate under v1.5 without changing its history or manifest."""
    invalid: list[str] = []
    blockers: list[str] = []
    not_verifiable: list[str] = []
    informational: list[str] = []
    if not isinstance(manifest, dict) or manifest.get("protocol_version") != "1.4":
        return {"status": "BLOQUEADO", "invalid": ["--compat-v1.4 requer manifesto protocol_version 1.4"],
                "blockers": [], "not_verifiable": [], "informational": []}
    candidates = manifest.get("candidates")
    if not isinstance(candidates, list):
        return {"status": "BLOQUEADO", "invalid": ["histórico candidates ausente"],
                "blockers": [], "not_verifiable": [], "informational": []}
    candidate = next((item for item in candidates if isinstance(item, dict) and item.get("id") == candidate_id), None)
    if candidate is None:
        return {"status": "BLOQUEADO", "invalid": [f"candidata não encontrada: {candidate_id}"],
                "blockers": [], "not_verifiable": [], "informational": []}
    generation_attempt = candidate.get("attempt_number")
    if not isinstance(generation_attempt, int) or isinstance(generation_attempt, bool):
        generation_attempt = None
        within_generation_policy = None
    else:
        within_generation_policy = 1 <= generation_attempt <= MAX_GENERATION_CALLS_PER_PAGE
        if not within_generation_policy:
            informational.append(
                f"candidata histórica da geração {generation_attempt}, fora do limite v1.5 de "
                f"{MAX_GENERATION_CALLS_PER_PAGE}; potencial visual retrospectivo não regulariza o processo"
            )
    candidate_path = _resolve(Path(manifest_path).parent, candidate.get("path"))
    if candidate_path is None or not candidate_path.is_file():
        blockers.append("arquivo da candidata não está disponível para comparar fingerprint")
    else:
        actual_hash = sha256_file(candidate_path)
        if candidate.get("sha256") and str(candidate["sha256"]).upper() != actual_hash:
            blockers.append("SHA-256 da candidata diverge do registro v1.4")
    if candidate.get("canonical") is True:
        blockers.append("candidata histórica foi marcada canônica; avaliação retrospectiva não altera esse estado")
    inspection = candidate.get("inspection")
    if not isinstance(inspection, dict):
        return {"status": "BLOQUEADO", "invalid": ["inspeção histórica da candidata ausente"],
                "blockers": blockers, "not_verifiable": [], "informational": []}

    overlay = None
    if overlay_path is not None:
        try:
            overlay = json.loads(Path(overlay_path).read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError) as exc:
            invalid.append(f"overlay v1.5 ilegível: {exc}")
        if isinstance(overlay, dict):
            if overlay.get("candidate_id") != candidate_id:
                blockers.append("overlay aponta para candidate_id diferente")
            try:
                expected_manifest_hash = sha256_file(Path(manifest_path))
            except OSError:
                expected_manifest_hash = None
            if str(overlay.get("source_manifest_sha256", "")).upper() != expected_manifest_hash:
                blockers.append("overlay não corresponde ao fingerprint do manifesto-fonte")
            if str(overlay.get("candidate_sha256", "")).upper() != str(candidate.get("sha256", "")).upper():
                blockers.append("overlay não corresponde ao fingerprint da candidata registrada")
            if overlay.get("policy_version") != PROTOCOL_VERSION or overlay.get("assessment_type") != "RETROSPECTIVE_NOT_APPROVAL":
                invalid.append("overlay deve ser uma avaliação retrospectiva v1.5, sem aprovação")
            visual_inspection = overlay.get("visual_inspection")
            if not isinstance(visual_inspection, dict) or not visual_inspection.get("evidence"):
                invalid.append("overlay requer evidência explícita de inspeção visual")
            elif str(visual_inspection.get("candidate_sha256", "")).upper() != str(candidate.get("sha256", "")).upper():
                blockers.append("inspeção visual não corresponde ao SHA-256 da candidata")

    panel_count_observed = candidate.get("panel_count_observed")
    if panel_count_observed != manifest.get("panel_count"):
        blockers.append(f"contagem observada {panel_count_observed} diverge da contagem solicitada {manifest.get('panel_count')}")
    panel_audit = inspection.get("panel_audit")
    if not isinstance(panel_audit, list) or not panel_audit:
        not_verifiable.append("auditoria de molduras/painéis não foi registrada")
        panel_audit = []
    for item in panel_audit:
        if not isinstance(item, dict) or item.get("result") not in {"FAIL", "NOT_VERIFIABLE"}:
            continue
        geometry_record = item.get("panel_id") == "PAGE" or (
            item.get("geometry_expected") is not None and item.get("geometry_observed") is not None
        )
        if geometry_record and item.get("result") == "FAIL":
            informational.append(f"{item.get('panel_id', 'PAGE')}: variação geométrica histórica reclassificada como não bloqueante")
        elif item.get("result") == "NOT_VERIFIABLE":
            not_verifiable.append(f"{item.get('panel_id', 'painel')}: requisito histórico não verificável")
        elif item.get("severity") == "CRITICAL" or item.get("severity") == "MAJOR":
            blockers.append(f"{item.get('panel_id', 'painel')}: falha não geométrica {item.get('severity')}")

    legacy_reviews = inspection.get("visual_review")
    if not isinstance(legacy_reviews, list) or not legacy_reviews:
        not_verifiable.append("revisão histórica por personagem/painel ausente")
        legacy_reviews = []
    overrides = overlay.get("visual_review_overrides", []) if isinstance(overlay, dict) else []
    if not isinstance(overrides, list):
        invalid.append("visual_review_overrides do overlay deve ser lista")
        overrides = []
    legacy_copy = json.loads(json.dumps(legacy_reviews))
    for override in overrides:
        if not isinstance(override, dict) or not override.get("panel_id") or not override.get("character_id"):
            invalid.append("cada override deve identificar panel_id e character_id")
            continue
        match = next((row for row in legacy_copy if isinstance(row, dict)
                      and row.get("panel_id") == override.get("panel_id")
                      and row.get("character_id") == override.get("character_id")), None)
        if match is None:
            blockers.append(f"override sem observação histórica correspondente: {override.get('panel_id')}/{override.get('character_id')}")
            continue
        if match.get("result") != override.get("source_result") or match.get("severity") != override.get("source_severity"):
            blockers.append(f"override não identifica corretamente o registro anterior: {override.get('panel_id')}/{override.get('character_id')}")
            continue
        match.update({key: override[key] for key in
                      ("expected", "observed", "evidence", "severity", "result", "reason", "category", "impact_material")
                      if key in override})
    proxy = json.loads(json.dumps(manifest))
    proxy["visual_review"] = legacy_copy
    viv = validate_visual_review(proxy)
    blockers.extend(viv.get("blockers", []))
    invalid.extend(viv.get("invalid", []))
    not_verifiable.extend(viv.get("not_verifiable", []))

    page_review = overlay.get("page_review") if isinstance(overlay, dict) else None
    if overlay is not None:
        page_result = validate_page_review(manifest, page_review)
        blockers.extend(page_result.get("blockers", []))
        invalid.extend(page_result.get("invalid", []))
        not_verifiable.extend(page_result.get("not_verifiable", []))
        informational.extend(page_result.get("informational", []))
        if page_result.get("acceptable_art_variations"):
            informational.append(f"variações artísticas aceitas: {page_result['acceptable_art_variations']}")
    else:
        not_verifiable.append("overlay de revisão v1.5 com evidência visual e auditoria narrativa é obrigatório")
        text_record = inspection.get("text_and_editorial")
        if isinstance(text_record, str) and text_record.strip():
            informational.append("registro histórico de texto/ordem/editorial consultado; requer confirmação sob v1.5")
    status = "BLOQUEADO" if invalid or blockers else "NÃO VERIFICÁVEL" if not_verifiable else "POTENCIALMENTE APROVÁVEL"
    return {"status": status, "candidate_id": candidate_id, "historical_status": candidate.get("status"),
            "generation_attempt": generation_attempt, "within_generation_policy": within_generation_policy,
            "approval_granted": False, "policy_version": PROTOCOL_VERSION, "invalid": sorted(set(invalid)),
            "blockers": sorted(set(blockers)), "not_verifiable": sorted(set(not_verifiable)),
            "informational": informational,
            "note": "Avaliação retrospectiva somente leitura; não muda o status histórico nem aprova a página para publicação."}

def inspect_sequence(route: Path) -> dict[str, Any]:
    """Read numbered PNG pages and report gaps plus next page without writes."""
    if not route.exists() or not route.is_dir():
        return {"status": "BLOQUEADO", "route": str(route), "pages": [], "gaps": [],
                "issues": ["pasta da rota inexistente"], "last_contiguous_page": 0,
                "max_page": 0, "next_page": 1}
    pages: set[int] = set()
    issues: list[str] = []
    for item in route.iterdir():
        match = re.fullmatch(r"(\d{3,})\.png", item.name, flags=re.IGNORECASE)
        if not match or not item.is_file():
            continue
        problem = _file_problem(route, item.name, image=True)
        if problem:
            issues.append(problem)
            continue
        pages.add(int(match.group(1)))
    if not pages:
        return {"status": "BLOQUEADO" if issues else "PRONTO", "route": str(route), "pages": [],
                "gaps": [], "issues": issues, "last_contiguous_page": 0,
                "max_page": 0, "next_page": 1}
    maximum = max(pages)
    gaps = [number for number in range(1, maximum + 1) if number not in pages]
    contiguous = 0
    while contiguous + 1 in pages:
        contiguous += 1
    next_page = gaps[0] if gaps else maximum + 1
    return {
        "status": "BLOQUEADO" if gaps or issues else "PRONTO",
        "route": str(route), "pages": sorted(pages), "gaps": gaps, "issues": issues,
        "last_contiguous_page": contiguous, "max_page": maximum, "next_page": next_page,
    }

def _print_result(result: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print(f"Status: {result['status']}")
    if result.get("fingerprint"):
        print(f"Fingerprint: {result['fingerprint']}")
    if "last_contiguous_page" in result:
        print(f"Última página contínua: {result['last_contiguous_page']:03d}")
        print(f"Maior página existente: {result['max_page']:03d}")
        print(f"Próximo número sem sobrescrita: {result['next_page']:03d}")
        if result.get("gaps"):
            print("Lacunas: " + ", ".join(f"{n:03d}" for n in result["gaps"]))
        for issue in result.get("issues", []):
            print("PROBLEMA: " + issue)
    for item in result.get("invalid", []):
        print("ESTRUTURA: " + item)
    for item in result.get("blockers", []):
        print("BLOQUEIO: " + item)
    for item in result.get("not_verifiable", []):
        print("NÃO VERIFICÁVEL: " + item)
    for item in result.get("informational", []):
        print("INFORMATIVO: " + item)

def summarize_metrics(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate GTL outcomes, approval stages, and cross-page failure recurrences."""
    started: set[str] = set()
    approved: set[str] = set()
    first_approved: set[str] = set()
    blocked: set[str] = set()
    manual_pages: set[str] = set()
    visual_pages: set[str] = set()
    failure_pages: dict[str, set[str]] = {}
    failure_pages_by_character: dict[str, dict[str, set[str]]] = {}
    recurrence_groups: dict[tuple[str, str], set[str]] = {}
    calls_by_page: dict[str, int] = {}
    tool_rejections = failed_calls = rejected_candidates = corrections = interventions = 0
    legacy_recurrence_flags = 0
    technical_approval_pages: set[str] = set()
    artistic_reviewed_pages: set[str] = set()
    author_approval_pages: set[str] = set()
    candidate_total = candidate_approved = candidate_rejected = 0
    approved_art_variations: set[str] = set()
    blocked_persistent: set[str] = set()
    regeneration_events = 0
    justified_regeneration_events = 0
    geometry_only_regeneration_events = 0
    identity_regeneration_events = 0
    panel_count_regeneration_events = 0
    narrative_regeneration_events = 0
    known_credits = unknown_credit_calls = 0
    credits = 0
    for row in records:
        page_id = str(row.get("page_id") or f"{row.get('chapter_id', '?')}/{row.get('page_number', '?')}")
        if row.get("page_started") or row.get("generation_called") or row.get("blocked_before_generation"):
            started.add(page_id)
        generated = _is_image_generation(row)
        if generated:
            calls_by_page[page_id] = calls_by_page.get(page_id, 0) + 1
        if row.get("generation_called"):
            value = row.get("credits_consumed")
            if isinstance(value, int) and value >= 0:
                credits += value
                known_credits += 1
            else:
                unknown_credit_calls += 1
        if row.get("outcome") in ("APPROVED", "APPROVED_TECHNICAL", "APPROVED_AUTHOR"):
            approved.add(page_id)
            if row.get("attempt_number") == 1:
                first_approved.add(page_id)
            if row.get("acceptable_art_variation") or row.get("page_review_status") == "PRONTO_COM_VARIACOES_ARTISTICAS":
                approved_art_variations.add(page_id)
        approval = row.get("approval", {})
        approval = approval if isinstance(approval, dict) else {}
        technical_state = row.get("technical_review_status", approval.get("technical_review"))
        artistic_state = row.get("artistic_review_status", approval.get("artistic_review"))
        author_state = row.get("author_approval_status", approval.get("author_approval"))
        if row.get("outcome") == "APPROVED_TECHNICAL" or technical_state in {"APPROVED", "PASS"}:
            technical_approval_pages.add(page_id)
        if artistic_state in {"APPROVED", "PASS", "REJECTED"} or row.get("visual_review_done"):
            artistic_reviewed_pages.add(page_id)
        if row.get("outcome") == "APPROVED_AUTHOR" or author_state in {"APPROVED", "AUTHOR_APPROVED"}:
            author_approval_pages.add(page_id)
        candidate_events = row.get("candidate_events")
        if isinstance(candidate_events, list):
            candidate_total += len(candidate_events)
            candidate_approved += sum(1 for item in candidate_events if isinstance(item, dict) and item.get("status") == "APPROVED")
            candidate_rejected += sum(1 for item in candidate_events if isinstance(item, dict) and item.get("status") == "REJECTED")
        elif isinstance(row.get("candidate_count"), int):
            candidate_total += max(0, row["candidate_count"])
            candidate_rejected += max(0, int(row.get("rejected_candidates", 0) or 0))
            if row.get("outcome") in {"APPROVED", "APPROVED_TECHNICAL", "APPROVED_AUTHOR"}:
                candidate_approved += 1
        if row.get("outcome") in ("STOP_AUTHOR_DECISION", "BLOCKED_PERSISTENT_FAILURE"):
            blocked_persistent.add(page_id)
        reasons = row.get("regeneration_reason_categories", row.get("failure_categories", []))
        reason_set = {str(item).upper() for item in reasons} if isinstance(reasons, list) else set()
        if generated and isinstance(row.get("attempt_number"), int) and row["attempt_number"] > 1:
            regeneration_events += 1
            if _retry_justification_is_valid(row):
                justified_regeneration_events += 1
            if reason_set and reason_set <= {"GEOMETRY", "PANEL_GEOMETRY", "PAGE_GEOMETRY", "PAGE_ASPECT_RATIO"}:
                geometry_only_regeneration_events += 1
            if reason_set & {"IDENTITY", "CHARACTER_IDENTITY", "CANONICAL_IDENTITY", "WRONG_CHARACTER", "OUTFIT", "CANONICAL_STATE"}:
                identity_regeneration_events += 1
            if reason_set & {"PANEL_COUNT", "PANEL_MISSING", "PANEL_EXTRA", "PANEL_MERGED", "PANEL_SPLIT"}:
                panel_count_regeneration_events += 1
            if reason_set & {"NARRATIVE", "DIALOGUE", "DIALOGUE_LEGIBILITY", "CONTINUITY", "ACTION", "READING_ORDER"}:
                narrative_regeneration_events += 1
        if row.get("blocked_before_generation"):
            blocked.add(page_id)
        if row.get("author_intervention"):
            manual_pages.add(page_id)
            interventions += 1
        if row.get("visual_review_done"):
            visual_pages.add(page_id)
        if row.get("tool_rejected"):
            tool_rejections += 1
        if row.get("generation_called") and (row.get("tool_rejected") is True
                or row.get("tool_call_failed") is True
                or row.get("outcome") in {"TOOL_REJECTED", "CALL_FAILED", "ERROR"}):
            failed_calls += 1
        rejected_candidates += int(row.get("rejected_candidates", 0) or 0)
        corrections += int(row.get("corrections", 0) or 0)
        legacy_recurrence_flags += int(bool(row.get("recurrence")))
        failure_events = row.get("failure_events", [])
        event_categories = {
            str(event.get("category")).upper() for event in failure_events
            if isinstance(event, dict) and event.get("category")
        } if isinstance(failure_events, list) else set()
        for category in row.get("failure_categories", []):
            normalized_category = str(category).upper()
            failure_pages.setdefault(normalized_category, set()).add(page_id)
            if normalized_category not in event_categories:
                recurrence_groups.setdefault((normalized_category, ""), set()).add(page_id)
        if isinstance(failure_events, list):
            for event in failure_events:
                if not isinstance(event, dict) or not event.get("category"):
                    continue
                category = str(event["category"]).upper()
                character_id = str(event.get("character_id") or "")
                event_page_id = str(event.get("page_id") or page_id)
                failure_pages.setdefault(category, set()).add(event_page_id)
                recurrence_groups.setdefault((category, character_id), set()).add(event_page_id)
                if character_id:
                    failure_pages_by_character.setdefault(character_id, {}).setdefault(category, set()).add(event_page_id)
    approved_calls = sum(calls_by_page.get(page, 0) for page in approved)
    recurrence_details = {
        f"{category}:{character or 'UNSPECIFIED'}": {
            "category": category, "character_id": character or None,
            "distinct_pages": len(pages), "recurrence_count": max(0, len(pages) - 1),
            "pages": sorted(pages),
        }
        for (category, character), pages in sorted(recurrence_groups.items()) if len(pages) > 1
    }
    recurrence_categories = {
        category: {"distinct_pages": len(pages), "recurrence_count": max(0, len(pages) - 1),
                   "pages": sorted(pages)}
        for category, pages in sorted(failure_pages.items()) if len(pages) > 1
    }
    recurrence_characters = {
        character: {
            category: {"distinct_pages": len(pages), "recurrence_count": max(0, len(pages) - 1),
                       "pages": sorted(pages)}
            for category, pages in sorted(categories.items()) if len(pages) > 1
        }
        for character, categories in sorted(failure_pages_by_character.items())
        if any(len(pages) > 1 for pages in categories.values())
    }
    pages_with_generation = {page for page, count in calls_by_page.items() if count > 0}
    return {
        "attempt_rows": len(records),
        "pages_started": len(started),
        "pages_approved": len(approved),
        "pages_approved_first_attempt": len(first_approved),
        "generation_calls": sum(calls_by_page.values()),
        "tool_invocations": sum(1 for row in records if row.get("generation_called")),
        "calls_with_generation_outcome_unknown": sum(
            1 for row in records if row.get("generation_called") and row.get("tool_rejected") is not True
            and row.get("image_generated") is not True and not row.get("candidate_path")
            and not row.get("rejected_candidates")
            and row.get("outcome") not in {"CANDIDATE_GENERATED", "REJECTED", "APPROVED", "APPROVED_TECHNICAL", "APPROVED_AUTHOR"}
        ),
        "additional_generation_calls_justified": justified_regeneration_events,
        "regenerations_by_identity_failure": identity_regeneration_events,
        "regenerations_by_panel_count_failure": panel_count_regeneration_events,
        "regenerations_by_narrative_failure": narrative_regeneration_events,
        "regenerations_exclusively_geometric": geometry_only_regeneration_events,
        "justified_additional_generation_events": justified_regeneration_events,
        "additional_generation_events": regeneration_events,
        "target_regenerations_exclusively_geometric": 0,
        "pages_approved_with_acceptable_art_variations": len(approved_art_variations),
        "pages_blocked_by_persistent_relevant_failures": len(blocked_persistent),
        "tool_rejections": tool_rejections,
        "failed_tool_calls": failed_calls,
        "rejected_candidates": rejected_candidates,
        "corrections": corrections,
        "author_intervention_events": interventions,
        "pages_with_author_intervention": len(manual_pages),
        "failures_by_category_pages": {key: len(value) for key, value in sorted(failure_pages.items())},
        "visual_review_pages": len(visual_pages),
        "recurrences": sum(item["recurrence_count"] for item in recurrence_details.values()),
        "legacy_recurrence_flags": legacy_recurrence_flags,
        "recurrences_by_category": recurrence_categories,
        "recurrences_by_character": recurrence_characters,
        "cross_page_recurrence_groups": recurrence_details,
        "pages_approved_technical": len(technical_approval_pages),
        "pages_reviewed_artistic": len(artistic_reviewed_pages),
        "pages_approved_author": len(author_approval_pages),
        "candidates_counted": candidate_total if candidate_total else None,
        "candidates_approved": candidate_approved if candidate_total else None,
        "candidates_rejected": candidate_rejected if candidate_total else None,
        "pages_blocked_before_generation": len(blocked),
        "credits_consumed_known": credits,
        "calls_with_credit_unknown": unknown_credit_calls,
        "credit_observations_known": known_credits,
        "rates": {
            "first_attempt_approval_per_approved_page": (
                len(first_approved) / len(approved) if approved else None
            ),
            "mean_generation_calls_per_approved_page": (
                approved_calls / len(approved) if approved else None
            ),
            "approved_pages_per_page_with_generation": (
                len(approved & pages_with_generation) / len(pages_with_generation) if pages_with_generation else None
            ),
            "candidate_approval_yield": (
                candidate_approved / candidate_total if candidate_total else None
            ),
            "tool_rejection_per_generation_call": (
                tool_rejections / sum(1 for row in records if row.get("generation_called"))
                if any(row.get("generation_called") for row in records) else None
            ),
            "author_intervention_per_started_page": (
                len(manual_pages) / len(started) if started else None
            ),
        },
        "note": "Recorrências são contadas entre páginas distintas por categoria; por personagem exigem failure_events com character_id. Flags legadas são reportadas à parte. Créditos desconhecidos não viram zero, e taxas sem denominador suficiente são null.",
    }
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validador local somente leitura do Protocolo do Mangá v1.6")
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate", help="executa o Pre-Generation Gate de um manifesto JSON")
    validate.add_argument("manifest", type=Path)
    validate.add_argument("--expected-fingerprint", help="fingerprint registrado na pré-validação anterior")
    validate.add_argument("--compat-v1.4", dest="compat_v14", action="store_true", help="interpreta manifesto histórico v1.4 sob as regras v1.5")
    validate.add_argument("--compat-v1.5", dest="compat_v15", action="store_true", help="valida manifesto v1.5 como histórico; nunca libera geração")
    validate.add_argument("--json", action="store_true", help="saída estruturada")
    sequence = sub.add_parser("sequence", help="inspeciona a sequência numérica sem alterar arquivos")
    sequence.add_argument("route", type=Path)
    sequence.add_argument("--json", action="store_true", help="saída estruturada")
    review = sub.add_parser("review", help="valida VIV e verificações pós-geração já inspecionadas visualmente")
    review.add_argument("manifest", type=Path)
    review.add_argument("--compat-v1.4", dest="compat_v14", action="store_true", help="avalia candidata histórica sem mudar o manifesto-fonte")
    review.add_argument("--compat-v1.5", dest="compat_v15", action="store_true", help="revisa manifesto v1.5 em modo histórico sem aprovar geração")
    review.add_argument("--candidate-id", help="ID obrigatório para revisão retrospectiva v1.4")
    review.add_argument("--review-overlay", type=Path, help="avaliação v1.5 externa, rastreável e sem alterar histórico")
    review.add_argument("--json", action="store_true", help="saída estruturada")
    metrics = sub.add_parser("metrics", help="resume registros GTL em JSONL, sem gravar")
    metrics.add_argument("trace", type=Path)
    metrics.add_argument("--json", action="store_true", help="saída estruturada")
    args = parser.parse_args(argv)

    if args.command == "review":
        if not args.manifest.exists() or not args.manifest.is_file():
            result = {"status": "BLOQUEADO", "invalid": [],
                      "blockers": [f"manifesto inexistente: {args.manifest}"], "not_verifiable": []}
            _print_result(result, args.json)
            return 2
        try:
            manifest = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError) as exc:
            result = {"status": "BLOQUEADO", "invalid": [f"JSON ilegível: {exc}"],
                      "blockers": [], "not_verifiable": []}
            _print_result(result, args.json)
            return 3
        if not isinstance(manifest, dict):
            result = {"status": "BLOQUEADO", "invalid": ["raiz JSON deve ser objeto"],
                      "blockers": [], "not_verifiable": []}
        elif manifest.get("protocol_version") == "1.4":
            if not args.compat_v14:
                result = {"status": "BLOQUEADO", "invalid": ["manifesto histórico v1.4 requer --compat-v1.4"],
                          "blockers": [], "not_verifiable": []}
            elif not args.candidate_id:
                result = {"status": "BLOQUEADO", "invalid": ["revisão v1.4 requer --candidate-id"],
                          "blockers": [], "not_verifiable": []}
            else:
                result = review_legacy_candidate(manifest, args.manifest, args.candidate_id, args.review_overlay)
        elif manifest.get("protocol_version") == "1.5" and args.compat_v15:
            viv = validate_visual_review(manifest)
            page = validate_page_review(manifest)
            attempt = validate_attempt_history(manifest.get("trace", [])) if isinstance(manifest.get("trace", []), list) else {
                "status": "BLOQUEADO", "blockers": ["trace deve ser lista"], "informational": []}
            blockers = viv.get("blockers", []) + page.get("blockers", []) + attempt.get("blockers", [])
            invalid = viv.get("invalid", []) + page.get("invalid", [])
            unverified = viv.get("not_verifiable", []) + page.get("not_verifiable", [])
            status = "BLOCKED_REVIEW" if blockers or invalid else "REVIEW_NOT_VERIFIABLE" if unverified else "REVIEW_READY_HISTORICAL"
            result = {"status": status, "invalid": invalid, "blockers": blockers,
                      "not_verifiable": unverified, "technical_review": "PASS_HISTORICAL" if status == "REVIEW_READY_HISTORICAL" else status,
                      "artistic_review": "RECORDED" if not invalid else "INCOMPLETE",
                      "author_approval": "PENDING", "approval_granted": False}
        elif manifest.get("protocol_version") != PROTOCOL_VERSION:
            result = {"status": "BLOQUEADO", "invalid": [f"protocolo incompatível; esperado {PROTOCOL_VERSION}; use compatibilidade explícita para leitura histórica"],
                      "blockers": [], "not_verifiable": []}
        else:
            viv = validate_vil_review(manifest)
            page = validate_page_review(manifest)
            attempt = validate_attempt_history(manifest.get("trace", [])) if isinstance(manifest.get("trace", []), list) else {
                "status": "BLOQUEADO", "blockers": ["trace deve ser lista"], "informational": []}
            blockers = viv.get("blockers", []) + page.get("blockers", []) + attempt.get("blockers", [])
            invalid = viv.get("invalid", []) + page.get("invalid", [])
            unverified = viv.get("not_verifiable", []) + page.get("not_verifiable", [])
            informational = page.get("informational", []) + attempt.get("informational", [])
            if page.get("acceptable_art_variations"):
                informational.append(f"variações artísticas aceitáveis: {page['acceptable_art_variations']}")
            status = "BLOCKED_REVIEW" if blockers or invalid else "REVIEW_NOT_VERIFIABLE" if unverified else "REVIEW_READY"
            result = {"status": status, "invalid": invalid, "blockers": blockers,
                      "not_verifiable": unverified, "informational": informational,
                      "technical_review": "PASS" if status == "REVIEW_READY" else status,
                      "artistic_review": "RECORDED" if not invalid else "INCOMPLETE",
                      "author_approval": "PENDING", "identity_visual_review": viv["status"],
                      "page_review": page["status"], "attempt_policy": attempt["status"],
                      "approval_granted": False}
        _print_result(result, args.json)
        return 0 if result["status"] in ("REVIEW_READY", "REVIEW_READY_HISTORICAL", "POTENCIALMENTE APROVÁVEL") else 2

    if args.command == "metrics":
        if not args.trace.exists() or not args.trace.is_file():
            print(f"Registro GTL inexistente: {args.trace}")
            return 3
        try:
            rows = [json.loads(line) for line in args.trace.read_text(encoding="utf-8-sig").splitlines() if line.strip()]
            if any(not isinstance(row, dict) for row in rows):
                raise ValueError("cada linha JSONL precisa ser um objeto")
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            print(f"Registro GTL ilegível: {exc}")
            return 3
        result = summarize_metrics(rows)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            for key in ("attempt_rows", "pages_started", "pages_approved", "pages_approved_first_attempt",
                        "generation_calls", "tool_invocations", "calls_with_generation_outcome_unknown",
                        "failed_tool_calls", "pages_approved_technical", "pages_reviewed_artistic", "pages_approved_author",
                        "additional_generation_calls_justified", "additional_generation_events",
                        "regenerations_by_identity_failure", "regenerations_by_panel_count_failure",
                        "regenerations_by_narrative_failure", "regenerations_exclusively_geometric",
                        "pages_approved_with_acceptable_art_variations",
                        "pages_blocked_by_persistent_relevant_failures",
                        "tool_rejections", "rejected_candidates", "corrections",
                        "author_intervention_events", "recurrences", "legacy_recurrence_flags",
                        "pages_blocked_before_generation",
                        "credits_consumed_known", "calls_with_credit_unknown"):
                print(f"{key}: {result[key]}")
            print("rates: " + json.dumps(result["rates"], ensure_ascii=False))
            print(result["note"])
        return 0
    if args.command == "validate":
        if not args.manifest.exists() or not args.manifest.is_file():
            result = {"status": "BLOQUEADO", "invalid": [],
                      "blockers": [f"manifesto inexistente: {args.manifest}"],
                      "not_verifiable": [], "fingerprint": None}
            _print_result(result, args.json)
            return 2
        try:
            manifest = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
        except (OSError, json.JSONDecodeError) as exc:
            result = {"status": "BLOQUEADO", "invalid": [f"JSON ilegível: {exc}"],
                      "blockers": [], "not_verifiable": [], "fingerprint": None}
            _print_result(result, args.json)
            return 3
        result = validate_manifest(manifest, args.manifest.parent, args.expected_fingerprint,
                                   args.compat_v14, args.compat_v15)
        _print_result(result, args.json)
        return 0 if result["status"] in ("PAGE_READY", "VALIDADO_HISTORICO") else 2

    result = inspect_sequence(args.route)
    _print_result(result, args.json)
    return 0 if result["status"] == "PRONTO" else 2

if __name__ == "__main__":
    raise SystemExit(main())
