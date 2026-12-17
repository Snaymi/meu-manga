"""Protocol v1.6 gate, VIL, text, and recurrence regressions; fixtures are synthetic."""
from __future__ import annotations

import copy
import hashlib
import tempfile
import unittest
from pathlib import Path

import braincheck as bc

PNG = b"\x89PNG\r\n\x1a\nv1.6-test-image"


class ProtocolV16Regressions(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        (self.base / "refs").mkdir()
        (self.base / "source").mkdir()
        (self.base / "source" / "storyboard.md").write_text("P01 approved fixture", encoding="utf-8")
        (self.base / "source" / "profile.md").write_text("Canonical identity fixture", encoding="utf-8")
        (self.base / "refs" / "RYO.png").write_bytes(PNG + b"RYO")
        (self.base / "refs" / "STYLE.png").write_bytes(PNG + b"STYLE")
        self.manifest = self.make_manifest()

    def tearDown(self):
        self.temp.cleanup()

    def make_reference(self, ref_id, path, purpose, character_id=None, profile_id=None):
        file_path = self.base / path
        return {
            "id": ref_id, "path": path, "character_id": character_id, "profile_id": profile_id,
            "purpose": purpose, "active": True, "selected": True, "essential": True,
            "deliverability": "AVAILABLE", "sha256": bc.sha256_file(file_path),
            "status": "PREPARADA PARA ENVIO",
            "history": ["LOCALIZADA", "LIDA", "INSPECIONADA", "SELECIONADA", "PREPARADA PARA ENVIO"],
            "inspection": {"status": "PASS", "visual_subject_id": character_id or "STYLE-REF",
                           "evidence": "fixture visual inspected"},
            "delivery": {
                "route_id": "TEST-ROUTE", "prepared_status": "PREPARED",
                "attached_status": "NOT_ATTACHED", "attachment_evidence": None,
                "transmitted_status": "NOT_TRANSMITTED", "transmission_evidence": None,
                "tool_acceptance_status": "UNKNOWN", "acceptance_evidence": None,
            },
        }

    def make_manifest(self):
        profile_id = "RYO-P1"
        anchors = [
            {"id": "RYO-A1", "text": "cabelo castanho curto", "source_id": "S1"},
            {"id": "RYO-A2", "text": "olhos verdes", "source_id": "S1"},
        ]
        block_text = "RYO: cabelo castanho curto; olhos verdes"
        prepared = block_text + "\nFala: Olá 😅."
        member = {
            "character_id": "RYO", "profile_id": profile_id, "reference_ids": ["R-RYO"],
            "position": "centro", "action": "acena", "expression": "calmo", "form": "humana",
            "outfit_id": "RYO-OUTFIT", "hairstyle_id": "RYO-HAIR", "temporary_state": {},
            "prompt_anchor_ids": ["RYO-A1", "RYO-A2"], "occluded_anchor_ids": [], "occlusion_reason": None,
        }
        controls = {key: f"AUTHOR-APPROVED-{key}" for key in bc.ASL_CONTROL_DOMAINS}
        asl = {
            "profile_id": "ASL-UNSELECTED-FIXTURE", "version": "1.6-test", "sha256": None,
            "status": "APPROVED", "compatible_protocol_version": "1.6",
            "control_domains": list(bc.ASL_CONTROL_DOMAINS), "controls": controls,
            "style_reference_ids": ["R-ASL"],
            "approval": {"status": "AUTHOR_APPROVED", "evidence": "synthetic test fixture"},
        }
        asl["sha256"] = bc.canonical_json_hash(bc.asl_profile_payload(asl))
        return {
            "protocol_version": "1.6",
            "chapter": {"id": "TEST-CH12", "season": 2, "number": 12, "title": "fixture"},
            "page_number": 41,
            "storyboard": {"id": "SB-P041", "path": "source/storyboard.md", "status": "APPROVED"},
            "panel_count": 1, "reading_order": ["P01"], "roster": ["RYO"],
            "characters": [{"id": "RYO", "name": "Ryo", "aliases": []}],
            "profiles": [{
                "id": profile_id, "character_id": "RYO", "status": "ACTIVE", "valid_from_page": 1,
                "valid_to_page": None, "form": "humana", "outfit_id": "RYO-OUTFIT",
                "hairstyle_id": "RYO-HAIR", "temporary_state": {},
                "sources": [{"id": "S1", "path": "source/profile.md", "kind": "CANONICAL", "field": "identity"}],
                "anchors": anchors, "vil_requirements": list(bc.VIL_REVIEW_CATEGORIES),
            }],
            "references": [
                self.make_reference("R-RYO", "refs/RYO.png", "IDENTITY", "RYO", profile_id),
                self.make_reference("R-ASL", "refs/STYLE.png", "STYLE"),
            ],
            "asl": asl,
            "panels": [{
                "id": "P01", "timeline_id": "main", "expected_cast_ids": ["RYO"], "cast": [member],
                "composition": {"type": "livre"}, "objects": [], "transitions": [],
            }],
            "request": {
                "prepared_text": prepared,
                "prepared_sha256": hashlib.sha256(prepared.encode("utf-8")).hexdigest().upper(),
                "character_blocks": [{"panel_id": "P01", "character_id": "RYO", "text": block_text,
                                       "anchor_ids": ["RYO-A1", "RYO-A2"]}],
                "text_items": [{"id": "D1", "panel_id": "P01", "kind": "DIALOGUE", "speaker_id": "RYO",
                                "source_text": "*Olá 😅.*", "visible_text": "Olá 😅."}],
                "transmitted_text": None, "transmitted_sha256": None,
                "transmission": {"status": "PENDING", "reference_ids": [], "evidence": None},
            },
            "authorization": {"status": "AUTHORIZED", "authorized_by": "author fixture",
                              "scope_pages": [41], "evidence": "synthetic authorization"},
            "tool": {
                "name": "image_gen.imagegen", "mode": "fresh-image", "reference_limit": None,
                "api_gate_supported": False,
                "reference_route": {"status": "SUPPORTED", "route_id": "TEST-ROUTE",
                                     "mode": "fresh-image", "evidence": {"source": "test contract",
                                     "observed_at": "2026-12-17"}},
            },
            "candidates": [], "final_candidate_id": None, "trace": [],
        }

    def result(self, manifest=None, expected=None):
        return bc.validate_manifest(manifest or self.manifest, self.base, expected)

    def assert_state(self, result, structural, operational, page):
        self.assertEqual(result["STRUCTURAL_READY"], structural, result)
        self.assertEqual(result["OPERATIONAL_READY"], operational, result)
        self.assertEqual(result["PAGE_READY"], page, result)

    def vil_review(self, manifest=None):
        manifest = manifest or self.manifest
        checks = []
        for category in bc.VIL_REVIEW_CATEGORIES:
            checks.append({"category": category, "expected": "perfil vigente", "observed": "perfil observado",
                           "evidence": "inspeção visual do painel", "visibility": "VISIBLE", "result": "PASS"})
        return [{"panel_id": "P01", "character_id": "RYO", "checks": checks}]

    def test_v16_structural_operational_and_authorization_states_are_separate(self):
        result = self.result()
        self.assert_state(result, True, True, True)
        self.assertEqual(result["status"], "PAGE_READY")

    def test_essential_reference_without_delivery_route_blocks_operational_readiness(self):
        doc = copy.deepcopy(self.manifest)
        doc["references"][0]["deliverability"] = "NOT_AVAILABLE"
        result = self.result(doc)
        self.assert_state(result, True, False, False)
        self.assertEqual(result["status"], "BLOCKED_OPERATIONAL")

    def test_unknown_reference_route_blocks_operational_readiness(self):
        doc = copy.deepcopy(self.manifest)
        doc["tool"]["reference_route"]["status"] = "UNKNOWN"
        result = self.result(doc)
        self.assert_state(result, True, False, False)

    def test_reference_route_must_match_current_tool_mode(self):
        doc = copy.deepcopy(self.manifest)
        doc["tool"]["reference_route"]["mode"] = "edit-image"
        result = self.result(doc)
        self.assert_state(result, True, False, False)
        self.assertTrue(any("não corresponde ao modo" in item for item in result["operational_blockers"]))

    def test_reference_prepared_but_not_attached_to_transmitted_call_is_blocked(self):
        doc = copy.deepcopy(self.manifest)
        request = doc["request"]
        request["transmission"] = {"status": "TRANSMITTED", "reference_ids": ["R-RYO", "R-ASL"],
                                   "evidence": "synthetic call record"}
        request["transmitted_text"] = request["prepared_text"]
        request["transmitted_sha256"] = hashlib.sha256(request["transmitted_text"].encode("utf-8")).hexdigest().upper()
        result = self.result(doc)
        self.assert_state(result, True, False, False)
        self.assertTrue(any("não anexada" in item for item in result["operational_blockers"]))

    def test_tool_acceptance_unknown_stays_unknown_without_fabricated_receipt(self):
        result = self.result()
        self.assertTrue(result["OPERATIONAL_READY"])
        self.assertIsNone(self.manifest["references"][0]["delivery"]["acceptance_evidence"])
        self.assertEqual(self.manifest["references"][0]["delivery"]["tool_acceptance_status"], "UNKNOWN")

    def test_transmitted_prompt_and_attached_references_change_fingerprint(self):
        doc = copy.deepcopy(self.manifest)
        initial = self.result(doc)["fingerprint"]
        req = doc["request"]
        req["transmission"] = {"status": "TRANSMITTED", "reference_ids": ["R-RYO", "R-ASL"],
                               "evidence": "observed test call"}
        req["transmitted_text"] = req["prepared_text"]
        req["transmitted_sha256"] = hashlib.sha256(req["transmitted_text"].encode("utf-8")).hexdigest().upper()
        for ref in doc["references"]:
            delivery = ref["delivery"]
            delivery.update({"attached_status": "ATTACHED", "attachment_evidence": "observed attachment",
                             "transmitted_status": "TRANSMITTED", "transmission_evidence": "observed call"})
        result = self.result(doc, initial)
        self.assertNotEqual(initial, result["fingerprint"])
        self.assertIn("fingerprint registrado", " ".join(result["blockers"]))

    def test_asl_missing_pending_or_incompatible_never_releases_generation(self):
        absent = copy.deepcopy(self.manifest)
        del absent["asl"]
        self.assert_state(self.result(absent), False, False, False)
        pending = copy.deepcopy(self.manifest)
        pending["asl"]["status"] = "PENDING_AUTHOR_APPROVAL"
        pending["asl"]["approval"]["status"] = "PENDING"
        self.assert_state(self.result(pending), True, False, False)
        incompatible = copy.deepcopy(self.manifest)
        incompatible["asl"]["compatible_protocol_version"] = "1.5"
        self.assert_state(self.result(incompatible), False, False, False)

    def test_asl_profile_hash_covers_versioned_style_controls_and_references(self):
        doc = copy.deepcopy(self.manifest)
        doc["asl"]["controls"]["line_style"] = "different approved line style"
        result = self.result(doc)
        self.assertTrue(result["STRUCTURAL_READY"], result)
        self.assertFalse(result["OPERATIONAL_READY"], result)
        self.assertTrue(any("hash SHA-256" in item for item in result["operational_blockers"]))

    def test_malformed_unhashable_v16_status_fields_return_blockers_not_exceptions(self):
        doc = copy.deepcopy(self.manifest)
        doc["asl"]["status"] = []
        doc["asl"]["style_reference_ids"] = [{}]
        doc["request"]["transmission"]["status"] = {}
        doc["references"][0]["delivery"]["attached_status"] = []
        result = self.result(doc)
        self.assertFalse(result["STRUCTURAL_READY"])
        self.assertFalse(result["OPERATIONAL_READY"])
        vil_doc = copy.deepcopy(self.manifest)
        vil_doc["vil_review"] = self.vil_review(vil_doc)
        vil_doc["vil_review"][0]["checks"][0]["visibility"] = []
        vil_doc["vil_review"][0]["checks"][0]["result"] = {}
        self.assertEqual(bc.validate_vil_review(vil_doc)["status"], "BLOCKED")

    def test_undeclared_character_in_panel_is_a_structural_blocker(self):
        doc = copy.deepcopy(self.manifest)
        doc["panels"][0]["cast"].append({"character_id": "UNDECLARED"})
        result = self.result(doc)
        self.assertFalse(result["STRUCTURAL_READY"])
        self.assertTrue(any("elenco do painel" in item for item in result["blockers"]))

    def test_anatomical_laterality_reversal_blocks_vil_review(self):
        doc = copy.deepcopy(self.manifest)
        doc["vil_review"] = self.vil_review(doc)
        check = next(item for item in doc["vil_review"][0]["checks"] if item["category"] == "ANATOMICAL_LATERALITY")
        check.update({"expected": "ombro direito", "observed": "ombro esquerdo", "result": "FAIL"})
        result = bc.validate_vil_review(doc)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertTrue(any("ANATOMICAL_LATERALITY" in item for item in result["blockers"]))

    def test_occluded_permanent_scars_are_not_automatically_classified_as_failure(self):
        doc = copy.deepcopy(self.manifest)
        doc["vil_review"] = self.vil_review(doc)
        check = next(item for item in doc["vil_review"][0]["checks"] if item["category"] == "PERMANENT_SCARS")
        check.update({"visibility": "NOT_IN_FRAME", "result": "NOT_APPLICABLE",
                      "reason": "uniforme e enquadramento cobrem a área", "observed": "área encoberta"})
        self.assertEqual(bc.validate_vil_review(doc)["status"], "READY")

    def test_markdown_dialogue_conversion_preserves_emoji_and_rejects_text_change(self):
        result = self.result()
        self.assertTrue(result["STRUCTURAL_READY"], result)
        doc = copy.deepcopy(self.manifest)
        doc["request"]["text_items"][0]["visible_text"] = "Ola 😅."
        result = self.result(doc)
        self.assertFalse(result["STRUCTURAL_READY"])
        self.assertTrue(any("conversão Markdown" in item for item in result["blockers"]))

    def test_panel_count_and_reading_order_must_match_storyboard(self):
        bad_count = copy.deepcopy(self.manifest)
        bad_count["panel_count"] = 2
        self.assertFalse(self.result(bad_count)["STRUCTURAL_READY"])
        bad_order = copy.deepcopy(self.manifest)
        bad_order["reading_order"] = ["P02"]
        result = self.result(bad_order)
        self.assertFalse(result["STRUCTURAL_READY"])
        self.assertTrue(any("reading_order" in item for item in result["blockers"]))

    def page_review(self):
        categories = ["READING_ORDER", "NARRATIVE", "DIALOGUE_LEGIBILITY", "CONTINUITY",
                      "PANEL_COUNT", "TEXT_FIDELITY", "CAST_PRESENCE", "ASL_RENDERING"]
        return {
            "candidate_id": "CANDIDATE-1", "panel_count_expected": 1, "panel_count_observed": 1,
            "checks": [{"category": category, "expected": "aprovado", "observed": "conferido",
                        "evidence": "inspeção visual de teste", "severity": "MAJOR", "result": "PASS",
                        "impact_material": False} for category in categories],
        }

    def test_v16_page_review_requires_text_cast_panel_and_asl_categories(self):
        review = self.page_review()
        self.assertEqual(bc.validate_page_review(self.manifest, review)["status"], "PRONTO")
        review["checks"] = [item for item in review["checks"] if item["category"] != "TEXT_FIDELITY"]
        result = bc.validate_page_review(self.manifest, review)
        self.assertEqual(result["status"], "BLOQUEADO")
        self.assertTrue(any("TEXT_FIDELITY" in item for item in result["invalid"]))

    def test_v16_page_review_text_fidelity_failure_blocks_regardless_of_severity(self):
        review = self.page_review()
        check = next(item for item in review["checks"] if item["category"] == "TEXT_FIDELITY")
        check.update({"severity": "MINOR", "result": "FAIL", "impact_material": False})
        result = bc.validate_page_review(self.manifest, review)
        self.assertEqual(result["status"], "BLOQUEADO")
        self.assertTrue(any("TEXT_FIDELITY" in item for item in result["blockers"]))

    def test_failure_recurrence_is_counted_across_distinct_pages_and_characters(self):
        rows = [
            {"page_id": "P041", "failure_categories": ["IDENTITY"],
             "failure_events": [{"category": "IDENTITY", "character_id": "SNAYMI"}]},
            {"page_id": "P042", "failure_categories": ["IDENTITY"],
             "failure_events": [{"category": "IDENTITY", "character_id": "SNAYMI"},
                                {"category": "IDENTITY", "character_id": "SNAYMI"}]},
        ]
        metrics = bc.summarize_metrics(rows)
        self.assertEqual(metrics["recurrences"], 1)
        self.assertEqual(metrics["recurrences_by_category"]["IDENTITY"]["distinct_pages"], 2)
        self.assertEqual(metrics["recurrences_by_character"]["SNAYMI"]["IDENTITY"]["recurrence_count"], 1)

    def test_technical_artistic_and_author_approval_metrics_remain_separate(self):
        metrics = bc.summarize_metrics([
            {"page_id": "P041", "generation_called": True, "image_generated": True,
             "outcome": "APPROVED_TECHNICAL", "attempt_number": 1,
             "technical_review_status": "APPROVED", "artistic_review_status": "APPROVED",
             "author_approval_status": "PENDING", "visual_review_done": True},
            {"page_id": "P042", "generation_called": True, "tool_call_failed": True,
             "outcome": "CALL_FAILED", "attempt_number": 1, "credits_consumed": None},
        ])
        self.assertEqual(metrics["pages_approved_technical"], 1)
        self.assertEqual(metrics["pages_reviewed_artistic"], 1)
        self.assertEqual(metrics["pages_approved_author"], 0)
        self.assertEqual(metrics["failed_tool_calls"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
