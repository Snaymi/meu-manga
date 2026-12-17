"""Publication and autonomous-batch v1.7 regressions using temporary PNG fixtures."""
from __future__ import annotations

import copy
import hashlib
import json
import tempfile
import unittest
import zlib
from pathlib import Path

import batch
import publication as pub


def make_png(width: int = 1, height: int = 1, rgb: tuple[int, int, int] = (12, 34, 56)) -> bytes:
    def chunk(kind: bytes, payload: bytes) -> bytes:
        return (len(payload).to_bytes(4, "big") + kind + payload
                + (zlib.crc32(kind + payload) & 0xFFFFFFFF).to_bytes(4, "big"))
    raw = b"".join(b"\0" + bytes(rgb) * width for _ in range(height))
    ihdr = width.to_bytes(4, "big") + height.to_bytes(4, "big") + bytes((8, 2, 0, 0, 0))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def write_json(path: Path, value: dict) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    return pub.sha256_file(path)


class PublicationFixture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.route = self.base / "official"
        self.route.mkdir()
        self.event_dir = self.base / "publication-events"

    def tearDown(self):
        self.temp.cleanup()

    def build_request(self, number=1, *, route_prepages=0, exception=False, material_failure=False,
                      candidate_status=None, protocol_version="1.7", scope=None,
                      batch_id="BATCH-FIXTURE"):
        for page in range(1, route_prepages + 1):
            path = self.route / f"{page:03d}.png"
            if not path.exists():
                path.write_bytes(make_png(rgb=(page % 250, 7, 9)))
        package = self.base / f"pkg-{number:03d}"
        package.mkdir(exist_ok=True)
        candidate_path = package / "candidate.png"
        if not candidate_path.exists():
            candidate_path.write_bytes(make_png(rgb=(number % 250, 70, 90)))
        candidate_hash = pub.sha256_file(candidate_path)
        candidate_id = f"P{number:03d}-CAND-01"
        page_id = f"TEST-P{number:03d}"
        manifest = {
            "protocol_version": protocol_version, "chapter": {"id": "TEST"},
            "page_number": number, "canon_version": "immutable-fixture-v1",
            "candidates": [{"id": candidate_id, "path": "candidate.png", "sha256": candidate_hash,
                            "status": candidate_status or ("REJECTED" if exception else "CANDIDATE")}],
        }
        manifest_path = package / "manifest.json"
        manifest_hash = write_json(manifest_path, manifest)
        if material_failure:
            findings = [{"finding_id": "TEXT-P01", "description": "Texto extra material",
                         "result": "FAIL", "impact_material": True,
                         "evidence": "comparação visual com storyboard"}]
            tech, art = "BLOCKED_REVIEW", "REJECTED"
        elif exception:
            findings = [{"finding_id": "TEXT-P01", "description": "Texto extra material",
                         "result": "FAIL", "impact_material": True,
                         "evidence": "comparação visual com storyboard"}]
            tech, art = "BLOCKED_REVIEW", "REJECTED"
        else:
            findings = [{"finding_id": "PANEL_COUNT", "description": "Contagem conferida",
                         "result": "PASS", "impact_material": False,
                         "evidence": "inspeção visual integral"}]
            tech, art = "PASS", "PASS"
        review = {"page_id": page_id, "page_number": number, "candidate_id": candidate_id,
                  "candidate_sha256": candidate_hash, "manifest_sha256": manifest_hash,
                  "candidate_path": candidate_path.name, "review_complete": True,
                  "technical_review": tech, "artistic_review": art, "findings": findings}
        review_path = package / "review.json"
        review_hash = write_json(review_path, review)
        if exception:
            authorization = {"type": "AUTHOR_EXCEPTION", "status": "AUTHOR_APPROVED_WITH_EXCEPTIONS",
                             "scope": "SINGLE_PAGE_CANDIDATE", "page_id": page_id,
                             "page_number": number, "candidate_id": candidate_id,
                             "candidate_sha256": candidate_hash, "accepted_finding_ids": ["TEXT-P01"],
                             "decision_id": f"DECISION-{number:03d}", "authorized_by": "Author fixture",
                             "evidence": "Explicit author decision in test fixture",
                             "regeneration_avoided": True}
        else:
            authorization = {"type": "BATCH_PRODUCTION", "status": "AUTHORIZED",
                             "batch_id": batch_id, "scope_pages": scope or [number],
                             "authorized_by": "Author fixture", "evidence": "Explicit batch request"}
        authorization_path = package / "authorization.json"
        authorization_hash = write_json(authorization_path, authorization)
        request = {
            "protocol_version": "1.7", "page_id": page_id, "page_number": number,
            "candidate_id": candidate_id, "manifest_path": str(manifest_path),
            "manifest_sha256": manifest_hash, "review_path": str(review_path),
            "review_sha256": review_hash, "authorization_path": str(authorization_path),
            "authorization_sha256": authorization_hash, "sequence_route": str(self.route),
            "destination_path": str(self.route / f"{number:03d}.png"),
            "event_dir": str(self.event_dir),
        }
        return request, manifest_path, review_path, authorization_path, candidate_path


class PublicationV17Tests(PublicationFixture):
    def test_standard_batch_publication_does_not_fabricate_author_approval(self):
        request, *_ = self.build_request()
        result = pub.publish_request(request)
        self.assertEqual(result["status"], "PUBLISHED")
        self.assertEqual(result["event"]["author_approval"], "NOT_REQUIRED_FOR_CONFORMING_BATCH_PAGE")
        self.assertEqual(pub.sha256_file(Path(result["destination"])), result["event"]["candidate_sha256"])

    def test_exception_publication_preserves_original_review_and_canon(self):
        request, manifest_path, review_path, _, _ = self.build_request(exception=True, protocol_version="1.6")
        manifest_before = manifest_path.read_bytes()
        review_before = review_path.read_bytes()
        result = pub.publish_request(request)
        self.assertEqual(result["status"], "PUBLISHED_WITH_AUTHOR_EXCEPTIONS")
        self.assertEqual(result["event"]["technical_review"], "BLOCKED_REVIEW")
        self.assertEqual(result["event"]["artistic_review"], "REJECTED")
        self.assertTrue(result["event"]["published_with_exceptions"])
        self.assertEqual(result["event"]["accepted_deviations"][0]["finding_id"], "TEXT-P01")
        self.assertEqual(manifest_path.read_bytes(), manifest_before)
        self.assertEqual(review_path.read_bytes(), review_before)

    def test_exception_without_author_decision_is_blocked(self):
        request, *_ = self.build_request(exception=True, candidate_status="CANDIDATE")
        auth_path = Path(request["authorization_path"])
        auth = json.loads(auth_path.read_text(encoding="utf-8"))
        auth["status"] = "AUTHORIZED"
        request["authorization_sha256"] = write_json(auth_path, auth)
        with self.assertRaises(pub.PublicationError):
            pub.publish_request(request)

    def test_exception_with_wrong_candidate_hash_is_blocked(self):
        request, *_ = self.build_request(exception=True)
        auth_path = Path(request["authorization_path"])
        auth = json.loads(auth_path.read_text(encoding="utf-8"))
        auth["candidate_sha256"] = "0" * 64
        request["authorization_sha256"] = write_json(auth_path, auth)
        with self.assertRaises(pub.PublicationError):
            pub.publish_request(request)

    def test_material_failure_cannot_use_normal_batch_publication(self):
        request, *_ = self.build_request(material_failure=True)
        with self.assertRaises(pub.PublicationError):
            pub.publish_request(request)
        self.assertFalse((self.route / "001.png").exists())

    def test_attempted_overwrite_is_blocked_and_existing_bytes_remain(self):
        request, *_ = self.build_request(number=2, route_prepages=2)
        destination = self.route / "002.png"
        before = destination.read_bytes()
        with self.assertRaises(pub.PublicationError):
            pub.publish_request(request)
        self.assertEqual(destination.read_bytes(), before)

    def test_missing_or_corrupt_candidate_is_blocked(self):
        request, _, _, _, candidate = self.build_request()
        candidate.unlink()
        with self.assertRaises(pub.PublicationError):
            pub.publish_request(request)
        request, _, _, _, candidate = self.build_request(number=2)
        candidate.write_bytes(b"\x89PNG\r\n\x1a\ntruncated")
        manifest_path = Path(request["manifest_path"])
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["candidates"][0]["sha256"] = pub.sha256_file(candidate)
        request["manifest_sha256"] = write_json(manifest_path, manifest)
        review_path = Path(request["review_path"])
        review = json.loads(review_path.read_text(encoding="utf-8"))
        review["candidate_sha256"] = pub.sha256_file(candidate)
        review["manifest_sha256"] = request["manifest_sha256"]
        request["review_sha256"] = write_json(review_path, review)
        with self.assertRaises(pub.PublicationError):
            pub.publish_request(request)

    def test_hash_mismatch_is_blocked(self):
        request, _, _, _, candidate = self.build_request()
        candidate.write_bytes(make_png(rgb=(99, 98, 97)))
        with self.assertRaises(pub.PublicationError):
            pub.publish_request(request)

    def test_v16_manifest_is_compatible_with_current_batch_review_and_authorization(self):
        request, *_ = self.build_request(protocol_version="1.6")
        self.assertEqual(pub.publish_request(request)["status"], "PUBLISHED")

    def test_rejected_v16_candidate_still_requires_exception(self):
        request, *_ = self.build_request(protocol_version="1.6", exception=True,
                                         candidate_status="REJECTED")
        auth_path = Path(request["authorization_path"])
        auth = json.loads(auth_path.read_text(encoding="utf-8"))
        auth.update({"type": "BATCH_PRODUCTION", "status": "AUTHORIZED"})
        request["authorization_sha256"] = write_json(auth_path, auth)
        with self.assertRaises(pub.PublicationError):
            pub.publish_request(request)

    def test_gaps_block_publication(self):
        (self.route / "001.png").write_bytes(make_png())
        (self.route / "003.png").write_bytes(make_png())
        request, *_ = self.build_request(number=4)
        with self.assertRaises(pub.PublicationError):
            pub.publish_request(request)

    def test_noncanonical_or_duplicated_page_number_blocks_publication(self):
        (self.route / "001.png").write_bytes(make_png())
        (self.route / "0001.png").write_bytes(make_png())
        request, *_ = self.build_request(number=2)
        with self.assertRaises(pub.PublicationError):
            pub.publish_request(request)

    def test_safe_resume_after_atomic_save_before_event_commit(self):
        request, *_ = self.build_request()
        first = pub.publish_request(request, fault_at="after_commit")
        self.assertEqual(first["status"], "INTERRUPTED_AFTER_COMMIT")
        second = pub.publish_request(request)
        self.assertEqual(second["status"], "RESUMED_PUBLISHED")
        third = pub.publish_request(request)
        self.assertEqual(third["status"], "ALREADY_PUBLISHED")

    def test_tampered_publication_event_cannot_be_reused_as_approval_evidence(self):
        request, *_ = self.build_request()
        first = pub.publish_request(request)
        event_path = self.event_dir / f"{first['event_id']}.published.json"
        saved = json.loads(event_path.read_text(encoding="utf-8"))
        saved["author_approval"] = "AUTHOR_APPROVED"
        write_json(event_path, saved)
        with self.assertRaises(pub.PublicationError):
            pub.publish_request(request)

    def test_p048_real_candidate_and_author_record_isolated_in_temp_sequence(self):
        source = Path(r"K:\meu-manga\2° temporada\Capitulo 12 - Paz pós-tempestade\_execucao-v1.6-P048-edit-imagegen-20261217")
        if not source.exists():
            self.skipTest("pacote de evidências externo da P048 não está disponível nesta instalação")
        original = json.loads((source / "048.manifest.json").read_text(encoding="utf-8-sig"))
        original_candidate = original["candidates"][0]
        self.assertEqual(original_candidate["status"], "REJECTED")
        self.assertIsNone(original["final_candidate_id"])
        actual_candidate = source / original_candidate["path"]
        source_hash = pub.sha256_file(actual_candidate)
        self.assertEqual(source_hash, original_candidate["sha256"])
        official_page = source.parent / "048.png"
        official_hash_before = pub.sha256_file(official_page) if official_page.exists() else None
        if official_hash_before is not None:
            self.assertEqual(official_hash_before, source_hash)
        author_record = (source / "P048-author-approval-record-v1.6.md").read_text(encoding="utf-8")
        gtl = [json.loads(line) for line in (source / "GTL-P048-v1.6.jsonl").read_text(encoding="utf-8").splitlines()]
        decision = next(item for item in gtl if item.get("event_type") == "AUTHOR_APPROVAL")
        self.assertEqual(decision["candidate_sha256"], source_hash)
        self.assertEqual(decision["candidate_status_preserved"], "REJECTED")
        self.assertIn("O autor não autorizou nova geração", author_record)

        package = self.base / "p048-isolated-package"
        package.mkdir()
        copied_candidate = package / "candidate.png"
        copied_candidate.write_bytes(actual_candidate.read_bytes())
        candidate_hash = pub.sha256_file(copied_candidate)
        original_findings = original["page_review"]["checks"]
        finding_ids = {"NARRATIVE": "P02_EXTRA_DIALOGUE_NARRATIVE",
                       "TEXT_FIDELITY": "P02_EXTRA_DIALOGUE_TEXT_FIDELITY",
                       "CHARACTER_IDENTITY": "RILEY_HAIR_P03", "ASL_RENDERING": "ASL_B_HEADER"}
        material = [item for item in original_findings if item.get("result") == "FAIL"
                    and item.get("impact_material") is True]
        self.assertEqual(len(material), 4)  # quatro achados de revisão representam três desvios aceitos
        manifest = {"protocol_version": "1.6", "chapter": original["chapter"], "page_number": 48,
                    "candidates": [{"id": original_candidate["id"], "path": "candidate.png",
                                    "sha256": candidate_hash, "status": "REJECTED"}],
                    "source_manifest_sha256": pub.sha256_file(source / "048.manifest.json")}
        manifest_path = package / "manifest.json"
        manifest_hash = write_json(manifest_path, manifest)
        states = original["approval"]
        review_findings = []
        for finding in material:
            stable_id = finding_ids[finding["category"]]
            review_findings.append({"finding_id": stable_id, "description": finding["observed"],
                                    "result": finding["result"], "impact_material": True,
                                    "evidence": finding["evidence"]})
        # The author accepted three deviations; P02's extra dialogue appears in two
        # distinct material checks, both of which remain separately traceable here.
        review = {"page_id": "T2-C12-P048", "page_number": 48,
                  "candidate_id": original_candidate["id"], "candidate_sha256": candidate_hash,
                  "manifest_sha256": manifest_hash, "candidate_path": copied_candidate.name,
                  "review_complete": True, "technical_review": states["technical_review"],
                  "artistic_review": states["artistic_review"], "findings": review_findings}
        review_path = package / "review.json"
        review_hash = write_json(review_path, review)
        accepted_ids = [item["finding_id"] for item in review_findings]
        authorization = {"type": "AUTHOR_EXCEPTION", "status": "AUTHOR_APPROVED_WITH_EXCEPTIONS",
                         "scope": "SINGLE_PAGE_CANDIDATE", "page_id": "T2-C12-P048",
                         "page_number": 48, "candidate_id": original_candidate["id"],
                         "candidate_sha256": candidate_hash, "accepted_finding_ids": accepted_ids,
                         "decision_id": decision["event_id"], "authorized_by": "autor",
                         "evidence": states["author_approval_evidence"], "regeneration_avoided": True}
        auth_path = package / "authorization.json"
        auth_hash = write_json(auth_path, authorization)
        for page in range(1, 48):
            (self.route / f"{page:03d}.png").write_bytes(make_png(rgb=(page % 250, 1, 2)))
        request = {"protocol_version": "1.7", "page_id": "T2-C12-P048", "page_number": 48,
                   "candidate_id": original_candidate["id"], "manifest_path": str(manifest_path),
                   "manifest_sha256": manifest_hash, "review_path": str(review_path),
                   "review_sha256": review_hash, "authorization_path": str(auth_path),
                   "authorization_sha256": auth_hash, "sequence_route": str(self.route),
                   "destination_path": str(self.route / "048.png"), "event_dir": str(self.event_dir)}
        simulated = pub.publish_request(request)
        self.assertEqual(simulated["status"], "PUBLISHED_WITH_AUTHOR_EXCEPTIONS")
        self.assertEqual(pub.sha256_file(Path(simulated["destination"])), source_hash)
        if official_hash_before is None:
            self.assertFalse(official_page.exists())
        else:
            self.assertEqual(pub.sha256_file(official_page), official_hash_before)
        self.assertEqual(pub.sha256_file(source / "048.manifest.json"), manifest["source_manifest_sha256"])
        self.assertEqual(pub.sha256_file(actual_candidate), source_hash)


class BatchV17Tests(PublicationFixture):
    def batch_auth(self, pages):
        return {"type": "BATCH_PRODUCTION", "status": "AUTHORIZED", "batch_id": "TEN-PAGE-SIM",
                "scope_pages": pages, "authorized_by": "Author fixture", "evidence": "explicit 10-page request"}

    def test_ten_page_autonomous_batch_publishes_and_carries_continuity(self):
        pages = list(range(1, 11))
        auth = self.batch_auth(pages)
        contexts = {}
        seen_previous = []
        generated = []

        def adapter(page, attempt, previous, strategy):
            generated.append((page, attempt))
            seen_previous.append((page, previous.get("page_number") if previous else None))
            request, *_ = self.build_request(number=page, scope=pages, batch_id=auth["batch_id"])
            contexts[page] = request
            return {"image_generated": True, "tool_invocations": 1,
                    "candidate_id": f"P{page:03d}-CAND-01",
                    "review": {"review_complete": True, "technical_review": "PASS",
                               "artistic_review": "PASS", "findings": []},
                    "publication_context": {"page": page}}

        result = batch.run_batch(pages, auth, sequence_route=self.route,
                                 generate_and_review=adapter,
                                 make_publication_request=lambda page, _: contexts[page])
        self.assertEqual(result["status"], "COMPLETED")
        self.assertEqual(result["pages_completed"], pages)
        self.assertEqual(result["metrics"]["officially_saved_pages"], 10)
        self.assertEqual(result["metrics"]["autonomous_publications"], 10)
        self.assertEqual(result["metrics"]["author_approved_pages"], 0)
        self.assertEqual(result["metrics"]["pages_authorized"], 10)
        self.assertEqual(result["metrics"]["pages_completed"], 10)
        self.assertEqual(result["metrics"]["generation_calls"], 10)
        self.assertEqual(result["metrics"]["images_generated"], 10)
        self.assertEqual(result["metrics"]["tool_invocations"], 10)
        self.assertEqual(result["metrics"]["calls_with_credit_unknown"], 10)
        self.assertEqual(generated, [(number, 1) for number in pages])
        self.assertEqual(seen_previous, [(1, None)] + [(number, number - 1) for number in pages[1:]])
        self.assertTrue(all((self.route / f"{number:03d}.png").is_file() for number in pages))
        self.assertTrue(all(item["publication"]["event"]["author_approval"] ==
                            "NOT_REQUIRED_FOR_CONFORMING_BATCH_PAGE" for item in result["page_results"]))

    def test_batch_outside_authorized_scope_stops_before_generation(self):
        called = []
        with self.assertRaises(batch.BatchError):
            batch.run_batch([1, 2], self.batch_auth([1]), sequence_route=self.route,
                            generate_and_review=lambda *args: called.append(args),
                            make_publication_request=lambda *_: {})
        self.assertEqual(called, [])

    def test_batch_cannot_publish_under_a_different_authorization_id(self):
        contexts = {}
        def adapter(page, attempt, previous, strategy):
            request, *_ = self.build_request(number=page, scope=[page], batch_id="OTHER-BATCH")
            contexts[page] = request
            return {"image_generated": True, "candidate_id": "C1",
                    "review": {"review_complete": True, "technical_review": "PASS",
                               "artistic_review": "PASS", "findings": []},
                    "publication_context": {"page": page}}
        result = batch.run_batch([1], self.batch_auth([1]), sequence_route=self.route,
                                 generate_and_review=adapter,
                                 make_publication_request=lambda page, _: contexts[page])
        self.assertEqual(result["status"], "BLOCKED_AT_PAGE")
        self.assertFalse((self.route / "001.png").exists())

    def test_batch_cannot_expand_existing_generation_budget(self):
        with self.assertRaises(batch.BatchError):
            batch.run_batch([1], self.batch_auth([1]), sequence_route=self.route,
                            generate_and_review=lambda *_: {},
                            make_publication_request=lambda *_: {}, max_candidate_calls=4)

    def test_material_review_failure_is_not_promoted(self):
        called = []
        def adapter(*_):
            called.append(True)
            return {"image_generated": True, "candidate_id": "C1",
                    "review": {"review_complete": True, "technical_review": "BLOCKED_REVIEW",
                               "artistic_review": "REJECTED", "findings": [{"finding_id": "BAD",
                               "result": "FAIL", "impact_material": True}]}}
        result = batch.run_batch([1], self.batch_auth([1]), sequence_route=self.route,
                                 generate_and_review=adapter, make_publication_request=lambda *_: {})
        self.assertEqual(result["status"], "BLOCKED_AT_PAGE")
        self.assertEqual(result["page_results"][0]["status"], "REJECTED_NOT_PROMOTED")
        self.assertFalse((self.route / "001.png").exists())

    def test_directed_correction_then_conforming_page_publishes(self):
        contexts = {}
        def adapter(page, attempt, previous, strategy):
            if attempt == 1:
                return {"image_generated": True, "tool_invocations": 1, "candidate_id": "C1",
                        "review": {"review_complete": True, "technical_review": "BLOCKED_REVIEW",
                                   "artistic_review": "REJECTED", "findings": [{"finding_id": "TEXT",
                                   "result": "FAIL", "impact_material": True}]},
                        "next_attempt_strategy": "remover texto extra em P02, preservar elenco e composição"}
            self.assertIn("P02", strategy)
            request, *_ = self.build_request(number=page, batch_id=self.batch_auth([1])["batch_id"])
            contexts[page] = request
            return {"image_generated": True, "tool_invocations": 1, "candidate_id": "C2",
                    "review": {"review_complete": True, "technical_review": "PASS",
                               "artistic_review": "PASS", "findings": []},
                    "publication_context": {"page": page}}
        result = batch.run_batch([1], self.batch_auth([1]), sequence_route=self.route,
                                 generate_and_review=adapter,
                                 make_publication_request=lambda page, _: contexts[page])
        self.assertEqual(result["page_results"][0]["status"], "PUBLISHED")
        self.assertEqual(len(result["page_results"][0]["attempts"]), 2)

    def test_exhausted_correction_budget_stops_without_promotion(self):
        def adapter(page, attempt, previous, strategy):
            return {"image_generated": True, "candidate_id": f"C{attempt}",
                    "review": {"review_complete": True, "technical_review": "BLOCKED_REVIEW",
                               "artistic_review": "REJECTED", "findings": [{"finding_id": "TEXT",
                               "result": "FAIL", "impact_material": True}]},
                    "next_attempt_strategy": "tentativa direcionada" if attempt < 3 else None}
        result = batch.run_batch([1], self.batch_auth([1]), sequence_route=self.route,
                                 generate_and_review=adapter, make_publication_request=lambda *_: {},
                                 max_candidate_calls=3)
        self.assertEqual(len(result["page_results"][0]["attempts"]), 3)
        self.assertEqual(result["page_results"][0]["status"], "REJECTED_NOT_PROMOTED")
        self.assertFalse((self.route / "001.png").exists())

    def test_corrupt_previous_page_blocks_generation_before_next_page(self):
        (self.route / "001.png").write_bytes(b"\x89PNG\r\n\x1a\ninvalid")
        called = []
        with self.assertRaises(batch.BatchError):
            batch.run_batch([2], self.batch_auth([2]), sequence_route=self.route,
                            generate_and_review=lambda *args: called.append(args),
                            make_publication_request=lambda *_: {})
        self.assertEqual(called, [])

    def test_corrupt_earlier_official_page_blocks_batch_before_generation(self):
        (self.route / "001.png").write_bytes(b"\x89PNG\r\n\x1a\ninvalid")
        (self.route / "002.png").write_bytes(make_png())
        called = []
        with self.assertRaises(batch.BatchError):
            batch.run_batch([3], self.batch_auth([3]), sequence_route=self.route,
                            generate_and_review=lambda *args: called.append(args),
                            make_publication_request=lambda *_: {})
        self.assertEqual(called, [])

    def test_continuity_write_failure_stops_before_next_authorized_page(self):
        pages = [1, 2]
        contexts = {}
        generated = []
        def adapter(page, attempt, previous, strategy):
            generated.append(page)
            request, *_ = self.build_request(number=page, scope=pages, batch_id=self.batch_auth(pages)["batch_id"])
            contexts[page] = request
            return {"image_generated": True, "candidate_id": f"C{page}",
                    "review": {"review_complete": True, "technical_review": "PASS",
                               "artistic_review": "PASS", "findings": []},
                    "publication_context": {"page": page}}
        result = batch.run_batch(pages, self.batch_auth(pages), sequence_route=self.route,
                                 generate_and_review=adapter,
                                 make_publication_request=lambda page, _: contexts[page],
                                 on_published=lambda *_: (_ for _ in ()).throw(OSError("fixture ledger failure")))
        self.assertEqual(result["status"], "BLOCKED_AFTER_PUBLICATION")
        self.assertEqual(generated, [1])
        self.assertTrue((self.route / "001.png").is_file())
        self.assertFalse((self.route / "002.png").exists())

    def test_v17_metrics_separate_conformity_author_decisions_and_publications(self):
        run = {"pages_authorized": [1, 2, 3], "page_results": [
            {"page_number": 1, "status": "PUBLISHED", "attempts": [
                {"image_generated": True, "candidate_id": "C1", "status": "CONFORMING",
                 "technical_review": "PASS"}]},
            {"page_number": 2, "status": "PUBLISHED_WITH_AUTHOR_EXCEPTIONS", "attempts": [
                {"image_generated": True, "candidate_id": "C2", "status": "REJECTED_OR_INCOMPLETE",
                 "technical_review": "BLOCKED_REVIEW"}]},
            {"page_number": 3, "status": "REJECTED_NOT_PROMOTED", "attempts": [
                {"image_generated": True, "candidate_id": "C3", "status": "REJECTED_OR_INCOMPLETE",
                 "technical_review": "REJECTED"}]},
        ]}
        events = [
            {"event_type": "OFFICIAL_PUBLICATION", "event_id": "E1", "page_number": 1,
             "candidate_id": "C1",
             "publication_status": "PUBLISHED", "publication_type": "AUTONOMOUS_BATCH",
             "technical_review": "PASS", "author_approval": "NOT_REQUIRED_FOR_CONFORMING_BATCH_PAGE"},
            {"event_type": "OFFICIAL_PUBLICATION", "event_id": "E2", "page_number": 2,
             "candidate_id": "C2",
             "publication_status": "PUBLISHED_WITH_AUTHOR_EXCEPTIONS", "publication_type": "AUTHOR_EXCEPTION",
             "technical_review": "BLOCKED_REVIEW", "author_approval": "AUTHOR_APPROVED_WITH_EXCEPTIONS",
             "regeneration_avoided_by_author_decision": True},
        ]
        metrics = batch.summarize_v17_metrics([run], events)
        self.assertEqual(metrics["pages_authorized"], 3)
        self.assertEqual(metrics["pages_completed"], 2)
        self.assertEqual(metrics["technical_conforming_pages"], 1)
        self.assertEqual(metrics["author_approved_pages"], 1)
        self.assertEqual(metrics["author_approved_with_exceptions_pages"], 1)
        self.assertEqual(metrics["officially_saved_pages"], 2)
        self.assertEqual(metrics["autonomous_publications"], 1)
        self.assertEqual(metrics["exceptional_publications"], 1)
        self.assertEqual(metrics["rejected_candidates_without_promotion"], 1)
        self.assertEqual(metrics["pages_rejected_without_promotion"], 1)
        self.assertEqual(metrics["regenerations_avoided_by_author_decision"], 1)


if __name__ == "__main__":
    unittest.main()
