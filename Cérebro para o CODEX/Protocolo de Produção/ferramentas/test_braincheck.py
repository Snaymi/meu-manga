"""Local regression simulations. Fixtures live in temporary folders."""
from __future__ import annotations
import copy
import hashlib
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import braincheck as bc

PNG = b"\x89PNG\r\n\x1a\nunit-test-reference"

class BrainCheckRegressions(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        (self.base / "refs").mkdir()
        (self.base / "source").mkdir()
        (self.base / "source" / "profile.txt").write_text("authorized source fixture", encoding="utf-8")
        (self.base / "source" / "storyboard.txt").write_text("approved storyboard fixture", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def add_character(self, doc, cid, name, panel_index=0):
        (self.base / f"refs/{cid}.png").write_bytes(PNG + cid.encode("ascii"))
        char = {"id": cid, "name": name, "aliases": []}
        profile = {
            "id": f"{cid}-P1", "character_id": cid, "status": "ACTIVE",
            "valid_from_page": 1, "valid_to_page": None, "form": "BASE",
            "outfit_id": f"{cid}-OUTFIT", "hairstyle_id": f"{cid}-HAIR",
            "temporary_state": {}, "sources": [
                {"id": f"S-{cid}", "path": "source/profile.txt", "kind": "CANONICAL", "field": "identity"}
            ],
            "anchors": [
                {"id": f"{cid}-A1", "text": f"{cid} unique visual anchor one", "source_id": f"S-{cid}"},
                {"id": f"{cid}-A2", "text": f"{cid} unique visual anchor two", "source_id": f"S-{cid}"},
            ],
        }
        ref_path = self.base / f"refs/{cid}.png"
        ref_id = f"R-{cid}"
        ref = {
            "id": ref_id, "path": f"refs/{cid}.png", "character_id": cid,
            "profile_id": profile["id"], "purpose": "IDENTITY",
            "active": True, "selected": True, "essential": True, "deliverability": "AVAILABLE",
            "sha256": hashlib.sha256(ref_path.read_bytes()).hexdigest().upper(),
            "status": "PREPARADA PARA ENVIO",
            "history": ["LOCALIZADA", "LIDA", "INSPECIONADA", "SELECIONADA", "PREPARADA PARA ENVIO"],
            "inspection": {"status": "PASS", "visual_subject_id": cid, "evidence": "fixture subject inspected"},
        }
        doc["characters"].append(char)
        doc["roster"].append(cid)
        doc["profiles"].append(profile)
        doc["references"].append(ref)
        member = {
            "character_id": cid, "profile_id": profile["id"], "reference_ids": [ref_id],
            "position": "centro", "action": "aguarda", "expression": "neutra",
            "form": profile["form"], "outfit_id": profile["outfit_id"],
            "hairstyle_id": profile["hairstyle_id"], "temporary_state": {},
            "prompt_anchor_ids": [a["id"] for a in profile["anchors"]],
            "occluded_anchor_ids": [], "occlusion_reason": None,
        }
        doc["panels"][panel_index]["cast"].append(member)
        self.refresh_request(doc)
        return char, profile, ref, member

    def refresh_request(self, doc):
        blocks = []
        for panel in doc["panels"]:
            for member in panel["cast"]:
                profile = next(p for p in doc["profiles"] if p["id"] == member["profile_id"])
                ids = set(member.get("prompt_anchor_ids", []))
                phrases = [a["text"] for a in profile["anchors"] if a["id"] in ids]
                text = f"{member['character_id']}: " + "; ".join(phrases)
                blocks.append({"panel_id": panel["id"], "character_id": member["character_id"],
                               "text": text, "anchor_ids": list(member.get("prompt_anchor_ids", []))})
        prepared = "\n".join(block["text"] for block in blocks)
        doc["request"]["character_blocks"] = blocks
        doc["request"]["prepared_text"] = prepared
        doc["request"]["prepared_sha256"] = hashlib.sha256(prepared.encode("utf-8")).hexdigest().upper()

    def base_manifest(self):
        doc = {
            "protocol_version": "1.5",
            "chapter": {"id": "T2-C12", "season": 2, "number": 12, "title": "fixture"},
            "page_number": 29,
            "storyboard": {"id": "SB-P029", "path": "source/storyboard.txt", "status": "APPROVED"},
            "panel_count": 1, "roster": [], "characters": [], "profiles": [],
            "references": [], "panels": [{"id": "P01", "timeline_id": "main", "cast": [],
                                         "objects": [], "transitions": []}],
            "request": {"prepared_text": "", "prepared_sha256": "", "character_blocks": [],
                        "transmitted_text": None, "transmitted_sha256": None},
            "tool": {"name": "image_gen.imagegen", "reference_limit": None, "api_gate_supported": False},
            "candidates": [], "final_candidate_id": None,
        }
        self.add_character(doc, "RYO", "Ryo")
        return doc

    def result(self, doc, expected=None):
        return bc.validate_manifest(doc, self.base, expected, compat_v15=True)

    def assert_blocked(self, doc, fragment=None):
        result = self.result(doc)
        self.assertEqual(result["status"], "BLOQUEADO", result)
        if fragment:
            self.assertIn(fragment.casefold(), json.dumps(result, ensure_ascii=False).casefold())
        return result

    def assert_ready(self, doc):
        result = self.result(doc)
        self.assertEqual(result["status"], "VALIDADO_HISTORICO", result)
        self.assertFalse(result["PAGE_READY"])
        return result

    def page_review_fixture(self, expected=5, observed=5):
        return {
            "protocol_version": "1.5", "panel_count": expected,
            "page_review": {
                "candidate_id": "CAND-TEST", "panel_count_expected": expected,
                "panel_count_observed": observed, "checks": [
                    {"category": "READING_ORDER", "expected": "ordem esquerda-direita", "observed": "ordem clara",
                     "evidence": "inspeção visual do fluxo", "severity": "INFO", "result": "PASS"},
                    {"category": "NARRATIVE", "expected": "evento preservado", "observed": "evento preservado",
                     "evidence": "comparação com storyboard", "severity": "INFO", "result": "PASS"},
                    {"category": "DIALOGUE_LEGIBILITY", "expected": "falas legíveis", "observed": "falas legíveis",
                     "evidence": "leitura em tamanho de página", "severity": "INFO", "result": "PASS"},
                    {"category": "CONTINUITY", "expected": "estados contínuos", "observed": "estados contínuos",
                     "evidence": "comparação painel a painel", "severity": "INFO", "result": "PASS"},
                ],
            },
        }

    def replace_page_check(self, doc, category, result, severity="MAJOR", impact=True,
                           observed="falha material", expected="requisito preservado"):
        checks = doc["page_review"]["checks"]
        checks[:] = [check for check in checks if check["category"] != category]
        checks.append({"category": category, "expected": expected, "observed": observed,
                       "evidence": "inspeção direta da candidata", "severity": severity,
                       "result": result, "impact_material": impact})

    def test_T26_A_altura_diferente_com_cinco_paineis_aprova(self):
        doc = self.page_review_fixture()
        doc["page_review"]["checks"].append({"category": "GEOMETRY", "expected": "P01 19.2%",
            "observed": "P01 ocupa 25%", "evidence": "medição visual", "severity": "MAJOR",
            "result": "FAIL", "impact_material": False})
        result = bc.validate_page_review(doc)
        self.assertEqual(result["status"], "PRONTO", result)
        self.assertEqual(result["acceptable_art_variations"], 1)

    def test_T27_B_redistribuicao_horizontal_aceitavel_aprova_sem_tentativa_extra(self):
        doc = self.page_review_fixture()
        doc["page_review"]["checks"].append({"category": "COMPOSITION", "expected": "duas colunas balanceadas",
            "observed": "colunas redistribuídas", "evidence": "leitura preservada", "severity": "ART_VARIATION",
            "result": "ACCEPTABLE_VARIATION", "impact_material": False})
        self.assertEqual(bc.validate_page_review(doc)["status"], "PRONTO")
        self.assertEqual(bc.validate_page_review(doc)["acceptable_art_variations"], 1)

    def test_T28_C_quatro_paineis_quando_cinco_solicitados_rejeita(self):
        result = bc.validate_page_review(self.page_review_fixture(expected=5, observed=4))
        self.assertEqual(result["status"], "BLOQUEADO")
        self.assertTrue(any("quantidade observada" in text for text in result["blockers"]))

    def test_T29_D_seis_paineis_quando_cinco_solicitados_rejeita(self):
        result = bc.validate_page_review(self.page_review_fixture(expected=5, observed=6))
        self.assertEqual(result["status"], "BLOQUEADO")

    def test_T30_E_identidade_trocada_rejeita_independente_da_geometria(self):
        doc = self.base_manifest()
        doc["visual_review"] = [{"panel_id": "P01", "character_id": "RYO", "expected": "Ryo", "observed": "outro",
            "evidence": "rosto visível", "severity": "CRITICAL", "result": "FAIL", "category": "IDENTITY",
            "impact_material": False}]
        self.assertEqual(bc.validate_visual_review(doc)["status"], "BLOQUEADO")

    def test_T31_F_figurino_incorreto_rejeita(self):
        doc = self.base_manifest()
        doc["visual_review"] = [{"panel_id": "P01", "character_id": "RYO", "expected": "roupa vigente", "observed": "roupa errada",
            "evidence": "roupa visível", "severity": "MAJOR", "result": "FAIL", "category": "OUTFIT",
            "impact_material": False}]
        self.assertEqual(bc.validate_visual_review(doc)["status"], "BLOQUEADO")

    def test_T32_G_geometria_diferente_com_identidade_narrativa_preservadas_aprova(self):
        doc = self.page_review_fixture()
        doc["page_review"]["checks"].append({"category": "GEOMETRY", "expected": "grade planejada",
            "observed": "divisórias reposicionadas", "evidence": "cinco painéis e leitura intactos",
            "severity": "MAJOR", "result": "FAIL", "impact_material": False})
        self.assertEqual(bc.validate_page_review(doc)["status"], "PRONTO")

    def test_T33_H_dialogo_essencial_omitido_rejeita(self):
        doc = self.page_review_fixture()
        self.replace_page_check(doc, "DIALOGUE_LEGIBILITY", "FAIL", observed="fala essencial ausente")
        self.assertEqual(bc.validate_page_review(doc)["status"], "BLOQUEADO")

    def test_T34_I_enquadramento_alternativo_com_evento_preservado_aprova(self):
        doc = self.page_review_fixture()
        doc["page_review"]["checks"].append({"category": "COMPOSITION", "expected": "plano médio",
            "observed": "contra-plongée leve", "evidence": "ação e emoção continuam claras",
            "severity": "ART_VARIATION", "result": "ACCEPTABLE_VARIATION", "impact_material": False})
        self.assertEqual(bc.validate_page_review(doc)["status"], "PRONTO")

    def test_T35_J_personagem_indevvido_rejeita(self):
        doc = self.base_manifest()
        doc["panels"][0]["cast"].append(copy.deepcopy(doc["panels"][0]["cast"][0]))
        doc["visual_review"] = [{"panel_id": "P01", "character_id": "RYO", "expected": "ausente", "observed": "aparece indevidamente",
            "evidence": "painel completo", "severity": "CRITICAL", "result": "FAIL", "category": "IDENTITY",
            "impact_material": True}]
        self.assertEqual(bc.validate_visual_review(doc)["status"], "BLOQUEADO")

    def test_T36_K_ordem_de_leitura_comprometida_rejeita(self):
        doc = self.page_review_fixture()
        self.replace_page_check(doc, "READING_ORDER", "FAIL", observed="leitura salta do P01 ao P04")
        self.assertEqual(bc.validate_page_review(doc)["status"], "BLOQUEADO")

    def test_T37_L_variacao_estetica_irrelevante_aprova(self):
        doc = self.page_review_fixture()
        doc["page_review"]["checks"].append({"category": "ARTISTIC_VARIATION", "expected": "luz neutra",
            "observed": "luz mais quente", "evidence": "identidade e tom preservados",
            "severity": "ART_VARIATION", "result": "ACCEPTABLE_VARIATION", "impact_material": False})
        self.assertEqual(bc.validate_page_review(doc)["status"], "PRONTO")

    def test_T38_M_aprovada_na_primeira_tentativa_nao_pode_gerar_de_novo(self):
        first = {"page_id": "T2-C12-P029", "attempt_number": 1, "generation_called": True,
                 "image_generated": True, "outcome": "APPROVED"}
        self.assertEqual(bc.validate_attempt_history([first])["status"], "PRONTO")
        second = {"page_id": first["page_id"], "attempt_number": 2, "generation_called": True,
                  "image_generated": True, "outcome": "REJECTED", "failure_categories": ["IDENTITY"],
                  "correction_justification": {"error": "x", "severity": "MAJOR", "impact": "material", "impact_material": True,
                    "hypothesis": "x", "change": "x", "protected_elements": "x", "strategy_id": "different"}}
        self.assertEqual(bc.validate_attempt_history([first, second])["status"], "BLOQUEADO")

    def test_T39_N_tres_geracoes_sem_aprovacao_exigem_parada(self):
        rows = [{"page_id": "T2-C12-P029", "attempt_number": 1, "generation_called": True,
                 "image_generated": True, "outcome": "REJECTED", "failure_categories": ["IDENTITY"]}]
        for attempt in (2, 3):
            rows.append({"page_id": "T2-C12-P029", "attempt_number": attempt, "generation_called": True,
                "image_generated": True, "outcome": "REJECTED", "failure_categories": ["IDENTITY"],
                "correction_justification": {"error": f"e{attempt}", "severity": "MAJOR", "impact": "material", "impact_material": True,
                    "hypothesis": "h", "change": f"c{attempt}", "protected_elements": "IDs", "strategy_id": f"s{attempt}"}})
        result = bc.validate_attempt_history(rows)
        self.assertEqual(result["status"], "BLOQUEADO")
        self.assertEqual(result["stop_required_pages"], ["T2-C12-P029"])
        rows[-1]["outcome"] = "STOP_AUTHOR_DECISION"
        result = bc.validate_attempt_history(rows)
        self.assertEqual(result["status"], "BLOQUEADO")
        self.assertEqual(result["stop_required_pages"], [])

    def test_T40_O_manifesto_v14_integro_e_compativel(self):
        doc = self.base_manifest()
        doc["protocol_version"] = "1.4"
        self.assertEqual(bc.validate_manifest(doc, self.base)["status"], "BLOCKED_STRUCTURAL")
        result = bc.validate_manifest(doc, self.base, compat_v14=True)
        self.assertEqual(result["status"], "VALIDADO_HISTORICO", result)
        self.assertFalse(result["PAGE_READY"])
        self.assertIn("v1.4", result["compatibility"])

    def test_T41_P_corte_de_conteudo_essencial_rejeita_pelo_impacto_narrativo(self):
        doc = self.page_review_fixture()
        self.replace_page_check(doc, "NARRATIVE", "FAIL", observed="clímax cortado pela moldura",
                                expected="acontecimento completo", impact=True)
        result = bc.validate_page_review(doc)
        self.assertEqual(result["status"], "BLOQUEADO")
        self.assertTrue(any("NARRATIVE" in text for text in result["blockers"]))

    def test_T42_Q_caracteristicas_de_dois_personagens_misturadas_rejeita(self):
        doc = self.base_manifest()
        doc["visual_review"] = [{"panel_id": "P01", "character_id": "RYO", "expected": "ID exclusivo de Ryo",
            "observed": "rosto/orelhas de outro ID", "evidence": "face e anatomia visíveis",
            "severity": "CRITICAL", "result": "FAIL", "category": "IDENTITY", "impact_material": True}]
        self.assertEqual(bc.validate_visual_review(doc)["status"], "BLOQUEADO")

    def test_T43_R_geometria_informativa_permite_pagina_e_progressao(self):
        doc = self.page_review_fixture()
        doc["page_review"]["checks"].append({"category": "GEOMETRY", "expected": "bloco inferior 43.8%",
            "observed": "bloco inferior 40%", "evidence": "ação/textos visíveis",
            "severity": "MAJOR", "result": "FAIL", "impact_material": False})
        self.assertEqual(bc.validate_page_review(doc)["status"], "PRONTO")
        route = self.base / "progress"
        route.mkdir()
        (route / "001.png").write_bytes(PNG)
        self.assertEqual(bc.inspect_sequence(route)["next_page"], 2)

    def test_T44_S_referencias_canonicas_insuficientes_bloqueiam_pregeracao(self):
        doc = self.base_manifest()
        doc["references"] = []
        doc["panels"][0]["cast"][0]["reference_ids"] = []
        self.assert_blocked(doc, "referência")

    def test_T45_T_multiplas_variacoes_toleraveis_nao_se_somam_em_erro(self):
        doc = self.page_review_fixture()
        for category in ("GEOMETRY", "COMPOSITION", "ARTISTIC_VARIATION"):
            doc["page_review"]["checks"].append({"category": category, "expected": "planta", "observed": "alternativa",
                "evidence": "conteúdo, leitura e personagens preservados", "severity": "ART_VARIATION",
                "result": "ACCEPTABLE_VARIATION", "impact_material": False})
        result = bc.validate_page_review(doc)
        self.assertEqual(result["status"], "PRONTO", result)
        self.assertEqual(result["acceptable_art_variations"], 3)

    def test_T46_contagens_booleanas_nao_passam_como_inteiros(self):
        doc = self.page_review_fixture()
        doc["panel_count"] = True
        doc["page_review"]["panel_count_expected"] = True
        doc["page_review"]["panel_count_observed"] = True
        self.assertEqual(bc.validate_page_review(doc)["status"], "BLOQUEADO")

    def test_T47_rejeicao_tecnica_nao_conta_imagem_gerada(self):
        result = bc.summarize_metrics([{
            "page_id": "T2-C12-P029", "generation_called": True, "tool_rejected": True,
            "outcome": "TOOL_REJECTED_BEFORE_IMAGE_GENERATION",
        }])
        self.assertEqual(result["generation_calls"], 0)
        self.assertEqual(result["tool_invocations"], 1)
        self.assertEqual(result["tool_rejections"], 1)

    def test_T48_nenhuma_geracao_pode_seguir_candidata_aprovada(self):
        rows = [{"page_id": "T2-C12-P029", "attempt_number": 1, "generation_called": True,
                 "image_generated": True, "outcome": "REJECTED", "failure_categories": ["IDENTITY"]}]
        rows.append({"page_id": "T2-C12-P029", "attempt_number": 2, "generation_called": True,
            "image_generated": True, "outcome": "APPROVED", "failure_categories": ["IDENTITY"],
            "correction_justification": {"error": "e2", "severity": "MAJOR", "impact": "material",
                "impact_material": True, "hypothesis": "h", "change": "c2",
                "protected_elements": "IDs", "strategy_id": "s2"}})
        rows.append({"page_id": "T2-C12-P029", "attempt_number": 3, "generation_called": True,
            "image_generated": True, "outcome": "REJECTED", "failure_categories": ["IDENTITY"],
            "correction_justification": {"error": "e3", "severity": "MAJOR", "impact": "material",
                "impact_material": True, "hypothesis": "h", "change": "c3",
                "protected_elements": "IDs", "strategy_id": "s3"}})
        result = bc.validate_attempt_history(rows)
        self.assertEqual(result["status"], "BLOQUEADO")
        self.assertTrue(any("aprovada" in message for message in result["blockers"]))

    def test_T49_review_cli_recusa_raiz_json_que_nao_e_objeto(self):
        path = self.base / "invalid-root.json"
        path.write_text("[]", encoding="utf-8")
        output = io.StringIO()
        with redirect_stdout(output):
            code = bc.main(["review", str(path), "--json"])
        self.assertEqual(code, 2)
        self.assertIn("raiz JSON deve ser objeto", output.getvalue())

    def test_T50_review_cli_permita_geometria_nao_material(self):
        doc = self.base_manifest()
        doc["page_review"] = self.page_review_fixture(expected=1, observed=1)["page_review"]
        doc["page_review"]["checks"].append({"category": "GEOMETRY", "expected": "layout A",
            "observed": "layout B", "evidence": "cinco/um painel e leitura preservados",
            "severity": "MAJOR", "result": "FAIL", "impact_material": False})
        doc["visual_review"] = [{"panel_id": "P01", "character_id": "RYO", "expected": "identidade Ryo",
            "observed": "identidade Ryo", "evidence": "inspeção visual fixture", "severity": "MINOR",
            "result": "PASS"}]
        doc["trace"] = []
        path = self.base / "review-v1.5.json"
        path.write_text(json.dumps(doc), encoding="utf-8")
        output = io.StringIO()
        with redirect_stdout(output):
            code = bc.main(["review", str(path), "--compat-v1.5", "--json"])
        self.assertEqual(code, 0, output.getvalue())
        self.assertIn('"status": "REVIEW_READY_HISTORICAL"', output.getvalue())

    def test_T01_troca_referencias_Fernanda_Miku(self):
        doc = self.base_manifest()
        self.assertEqual(bc.validate_visual_review(doc)["status"], "BLOQUEADO")
        missing_cast = copy.deepcopy(doc)
        del missing_cast["panels"][0]["cast"]
        self.assertEqual(bc.validate_visual_review(missing_cast)["status"], "BLOQUEADO")
        doc["visual_review"] = [{
            "panel_id": "P01", "character_id": "RYO", "expected": "âncora RYO-A1",
            "observed": "âncora observada", "evidence": "descrição de fixture",
            "severity": "MINOR", "result": "PASS",
        }]
        self.assertEqual(bc.validate_visual_review(doc)["status"], "PRONTO")
        doc["visual_review"][0]["result"] = "NOT_VERIFIABLE"
        self.assertEqual(bc.validate_visual_review(doc)["status"], "NÃO VERIFICÁVEL")
        doc["visual_review"][0]["result"] = "NOT_APPLICABLE"
        self.assertEqual(bc.validate_visual_review(doc)["status"], "BLOQUEADO")
        doc["visual_review"][0]["reason"] = "requisito fora do enquadramento"
        self.assertEqual(bc.validate_visual_review(doc)["status"], "PRONTO")
        doc["visual_review"][0]["severity"] = "MAJOR"
        doc["visual_review"][0]["result"] = "FAIL"
        self.assertEqual(bc.validate_visual_review(doc)["status"], "BLOQUEADO")

        doc = self.base_manifest()
        doc["references"][0]["inspection"]["visual_subject_id"] = "MIKU"
        self.assert_blocked(doc, "não corresponde")
        self.add_character(doc, "MIKU", "Miku")
        ref = doc["references"][0]
        ref["inspection"]["visual_subject_id"] = "RYO"
        ref["profile_id"] = "MIKU-P1"
        self.assert_blocked(doc, "perfil de outro personagem")

    def test_T02_ancora_discriminativa_Ryo_omitida(self):
        doc = self.base_manifest()
        member = doc["panels"][0]["cast"][0]
        member["prompt_anchor_ids"].remove("RYO-A2")
        self.refresh_request(doc)
        self.assert_blocked(doc, "RYO-A2")

    def test_T03_estado_mascara_Foros(self):
        doc = self.base_manifest()
        profile, member = doc["profiles"][0], doc["panels"][0]["cast"][0]
        profile["temporary_state"]["mask"] = "hand"
        member["temporary_state"]["mask"] = "worn"
        self.assert_blocked(doc, "temporary.mask")

    def test_T04_figurin_Layla_nao_vigente(self):
        doc = self.base_manifest()
        doc["panels"][0]["cast"][0]["outfit_id"] = "LAYLA-OUTFIT-OLD"
        self.assert_blocked(doc, "outfit_id")

    def test_T05_retorno_apos_quinze_paginas(self):
        doc = self.base_manifest()
        profile = bc.resolve_active_profile(doc["profiles"], "RYO", 16)
        self.assertIsNotNone(profile)
        self.assertEqual(profile["id"], "RYO-P1")
        self.assertEqual(self.assert_ready(doc)["status"], "VALIDADO_HISTORICO")

    def test_T06_Fernanda_muda_roupa_e_penteado_sem_evento(self):
        doc = self.base_manifest()
        member = doc["panels"][0]["cast"][0]
        member["outfit_id"] = "OUTFIT-NEW"
        member["hairstyle_id"] = "HAIR-NEW"
        result = self.assert_blocked(doc, "mudança não autorizada")
        self.assertTrue(any("outfit_id" in x for x in result["blockers"]))
        self.assertTrue(any("hairstyle_id" in x for x in result["blockers"]))

    def test_T07_transicao_draconica_humanoide_autorizada(self):
        doc = self.base_manifest()
        profile, panel, member = doc["profiles"][0], doc["panels"][0], doc["panels"][0]["cast"][0]
        profile["form"] = "DRAGON"
        member["form"] = "HUMANOID"
        panel["transitions"].append({
            "character_id": "RYO", "field": "form", "from": "DRAGON", "to": "HUMANOID",
            "authorized_by": "roteiro autorizado", "event_id": "EV-01", "source_path": "source/storyboard.txt",
        })
        self.assert_ready(doc)

    def test_T08_cena_coletiva_seis_personagens_sem_limite_arbitrario(self):
        doc = self.base_manifest()
        for cid, name in (("LAYLA", "Layla"), ("FOROS", "Foros"), ("SOLAS", "Solas"),
                          ("KAEL-RIVAL", "Kael"), ("ESCANOR", "Escanor")):
            self.add_character(doc, cid, name)
        self.assertEqual(len(doc["panels"][0]["cast"]), 6)
        self.assert_ready(doc)

    def test_T09_referencia_inexistente(self):
        doc = self.base_manifest()
        doc["references"][0]["path"] = "refs/missing.png"
        self.assert_blocked(doc, "inexistente")

    def test_T10_referencia_vazia(self):
        doc = self.base_manifest()
        (self.base / "refs/RYO.png").write_bytes(b"")
        doc["references"][0]["sha256"] = hashlib.sha256(b"").hexdigest().upper()
        self.assert_blocked(doc, "vazio")

    def test_T11_referencia_inativa_selecionada(self):
        doc = self.base_manifest()
        doc["references"][0]["active"] = False
        self.assert_blocked(doc, "inativa selecionada")

    def test_T12_evidencias_de_estado_sem_fabricar_aceitacao(self):
        doc = self.base_manifest()
        ref = doc["references"][0]
        ref["status"] = "ENVIADA"
        ref["history"].append("ENVIADA")
        self.assert_blocked(doc, "envio da referência")

        doc = self.base_manifest()
        ref = doc["references"][0]
        ref["status"] = "NÃO VERIFICÁVEL"
        ref["history"].append("NÃO VERIFICÁVEL")
        result = self.assert_ready(doc)
        self.assertTrue(any("nenhum recibo" in x for x in result["not_verifiable"]))
        self.assertFalse(ref.get("acceptance_evidence"))

        doc = self.base_manifest()
        ref = doc["references"][0]
        ref["status"] = "VALIDADA NO RESULTADO"
        ref["history"].append("VALIDADA NO RESULTADO")
        self.assert_blocked(doc, "no resultado sem evidência")
        ref["result_validation"] = {"status": "PASS", "evidence": "fixture visual review"}
        self.assert_ready(doc)

        doc = self.base_manifest()
        ref = doc["references"][0]
        ref["status"] = "ACEITA PELA FERRAMENTA"
        ref["history"].append("ACEITA PELA FERRAMENTA")
        self.assert_blocked(doc, "aceitação da referência")
    def test_T13_pagina_anterior_nao_fonte_canonica(self):
        doc = self.base_manifest()
        doc["profiles"][0]["sources"][0]["kind"] = "PREVIOUS_PAGE"
        self.assert_blocked(doc, "não canônica/identitária")

    def test_T14_correcao_com_escopo_e_revalidacao(self):
        doc = self.base_manifest()
        for cid, name in (("LAYLA", "Layla"), ("FOROS", "Foros"), ("SOLAS", "Solas"),
                          ("KAEL-RIVAL", "Kael"), ("ESCANOR", "Escanor")):
            self.add_character(doc, cid, name)
        second_panel = copy.deepcopy(doc["panels"][0])
        second_panel["id"] = "P02"
        doc["panels"].append(second_panel)
        doc["panel_count"] = 2
        self.refresh_request(doc)
        doc["correction_plan"] = {
            "target_character_id": "RYO", "panel_ids": ["P01"],
            "protected_character_ids": ["LAYLA", "FOROS", "SOLAS", "KAEL-RIVAL", "ESCANOR"],
            "method": "FULL_PAGE_REGENERATION",
            "capability_confirmed": False, "revalidate_all": True,
        }
        self.assert_blocked(doc, "todos os painéis da página")
        doc["correction_plan"]["panel_ids"] = ["P01", "P02"]
        self.assert_ready(doc)

    def test_T15_limite_de_referencias_desconhecido_nao_inventado(self):
        doc = self.base_manifest()
        for n in range(2, 7):
            image = self.base / f"refs/R{n}.png"
            image.write_bytes(PNG + str(n).encode("ascii"))
            doc["references"].append({
                "id": f"R-EXTRA-{n}", "path": f"refs/R{n}.png", "character_id": "RYO",
                "profile_id": "RYO-P1", "purpose": "IDENTITY", "active": True, "selected": True,
                "essential": True, "deliverability": "AVAILABLE",
                "sha256": hashlib.sha256(image.read_bytes()).hexdigest().upper(),
                "status": "PREPARADA PARA ENVIO",
                "history": ["LOCALIZADA", "LIDA", "INSPECIONADA", "SELECIONADA", "PREPARADA PARA ENVIO"],
                "inspection": {"status": "PASS", "visual_subject_id": "RYO", "evidence": "fixture"},
            })
        doc["panels"][0]["cast"][0]["reference_ids"] = [r["id"] for r in doc["references"]]
        result = self.assert_ready(doc)
        self.assertIsNone(doc["tool"]["reference_limit"])
        self.assertTrue(any("limite técnico" in x for x in result["not_verifiable"]))

    def test_T16_Kael_e_Kael_Vorran_IDs_distintos(self):
        doc = self.base_manifest()
        self.add_character(doc, "KAEL-RIVAL", "Kael")
        self.add_character(doc, "KAEL-VORRAN", "Kael Vorran")
        ids = [c["id"] for c in doc["characters"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assert_ready(doc)

    def test_T17_variacao_de_luz_nao_muda_identidade(self):
        doc = self.base_manifest()
        doc["panels"][0]["lighting"] = "contraluz dourada"
        self.assert_ready(doc)

    def test_T18_caracteristica_oculta_com_justificativa_de_camera(self):
        doc = self.base_manifest()
        member = doc["panels"][0]["cast"][0]
        member["occluded_anchor_ids"] = ["RYO-A2"]
        member["occlusion_reason"] = "close lateral; segundo traço fora do enquadramento"
        member["prompt_anchor_ids"].remove("RYO-A2")
        self.refresh_request(doc)
        self.assert_ready(doc)

    def test_T19_objeto_muda_de_proprietario_sem_transicao(self):
        doc = self.base_manifest()
        self.add_character(doc, "MIKU", "Miku")
        first = doc["panels"][0]
        first["objects"] = [{"id": "SWORD-1", "owner_id": "RYO", "state": "held", "location": "right_hand"}]
        second = copy.deepcopy(first)
        second["id"] = "P02"
        second["objects"] = [{"id": "SWORD-1", "owner_id": "MIKU", "state": "held", "location": "right_hand"}]
        doc["panels"].append(second)
        doc["panel_count"] = 2
        self.refresh_request(doc)
        self.assert_blocked(doc, "SWORD-1.owner_id")

    def test_T20_todas_as_contagens_de_um_a_nove_sao_validas(self):
        original = self.base_manifest()
        for count in range(1, 10):
            with self.subTest(panel_count=count):
                doc = copy.deepcopy(original)
                doc["panels"] = [copy.deepcopy(original["panels"][0])]
                for n in range(2, count + 1):
                    panel = copy.deepcopy(original["panels"][0])
                    panel["id"] = f"P{n:02d}"
                    doc["panels"].append(panel)
                doc["panel_count"] = count
                self.refresh_request(doc)
                self.assert_ready(doc)

    def test_T21_splash_coletiva_de_um_painel(self):
        doc = self.base_manifest()
        for cid, name in (("LAYLA", "Layla"), ("FOROS", "Foros"), ("SOLAS", "Solas"),
                          ("KAEL-RIVAL", "Kael"), ("ESCANOR", "Escanor")):
            self.add_character(doc, cid, name)
        doc["panels"][0]["composition"] = {"type": "SPLASH", "narrative_panels": 1}
        self.assertEqual(doc["panel_count"], 1)
        self.assertEqual(len(doc["panels"][0]["cast"]), 6)
        self.assert_ready(doc)

    def test_T22_manifesto_incompleto_bloqueia(self):
        doc = self.base_manifest()
        del doc["storyboard"]
        result = self.result(doc)
        self.assertEqual(result["status"], "BLOQUEADO")
        self.assertIn("storyboard", json.dumps(result, ensure_ascii=False))
        malformed = self.base_manifest()
        malformed["roster"] = [["RYO"]]
        self.assert_blocked(malformed, "ID do roster")

    def test_T23_pedido_alterado_invalida_fingerprint(self):
        doc = self.base_manifest()
        recorded = self.assert_ready(doc)["fingerprint"]
        doc["request"]["prepared_text"] += "\nchanged after check"
        doc["request"]["prepared_sha256"] = hashlib.sha256(
            doc["request"]["prepared_text"].encode("utf-8")
        ).hexdigest().upper()
        result = self.result(doc, expected=recorded)
        self.assertEqual(result["status"], "BLOQUEADO")
        self.assertIn("fingerprint registrado", json.dumps(result, ensure_ascii=False))

        doc = self.base_manifest()
        doc["request"]["transmitted_text"] = doc["request"]["prepared_text"] + " altered"
        doc["request"]["transmitted_sha256"] = hashlib.sha256(
            doc["request"]["transmitted_text"].encode("utf-8")
        ).hexdigest().upper()
        self.assert_blocked(doc, "diverge do pedido preparado")

    def test_T24_candidata_rejeitada_nao_pode_ser_final(self):
        doc = self.base_manifest()
        doc["candidates"] = [{"id": "CAND-1", "status": "REJECTED", "canonical": False}]
        doc["final_candidate_id"] = "CAND-1"
        self.assert_blocked(doc, "promovida indevidamente")

    def test_T25_sequencia_descobre_proxima_pagina_sem_escrever(self):
        route = self.base / "route"
        route.mkdir()
        payload = b"\x89PNG\r\n\x1a\npage"
        for n in (1, 2, 3, 5):
            (route / f"{n:03d}.png").write_bytes(payload + bytes([n]))
        before = {p.name: p.read_bytes() for p in route.iterdir()}
        result = bc.inspect_sequence(route)
        self.assertEqual(result["status"], "BLOQUEADO")
        self.assertEqual(result["gaps"], [4])
        self.assertEqual(result["next_page"], 4)
        self.assertEqual({p.name: p.read_bytes() for p in route.iterdir()}, before)
        continuous = self.base / "continuous"
        continuous.mkdir()
        for n in (1, 2, 3):
            (continuous / f"{n:03d}.png").write_bytes(payload + bytes([n]))
        self.assertEqual(bc.inspect_sequence(continuous)["next_page"], 4)

        trace = self.base / "trace.jsonl"
        trace.write_text(json.dumps({
            "page_id": "fixture-1", "page_started": True, "generation_called": True,
            "credits_consumed": None, "outcome": "APPROVED", "attempt_number": 1,
            "visual_review_done": True,
        }) + "\n", encoding="utf-8")
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(bc.main(["metrics", str(trace), "--json"]), 0)
        metrics = json.loads(output.getvalue())
        self.assertEqual(metrics["generation_calls"], 1)
        self.assertEqual(metrics["calls_with_credit_unknown"], 1)
        self.assertEqual(metrics["pages_approved_first_attempt"], 1)

    def test_T51_review_legacy_explicitly_flags_attempt_beyond_v15_limit(self):
        candidate_image = self.base / "legacy-candidate.png"
        candidate_image.write_bytes(PNG)
        manifest = {
            "protocol_version": "1.4",
            "panel_count": 5,
            "candidates": [{
                "id": "T2-C12-P029-CAND-04",
                "path": candidate_image.name,
                "sha256": bc.sha256_file(candidate_image),
                "attempt_number": 4,
                "status": "REJECTED",
                "canonical": False,
                "panel_count_observed": 5,
                "inspection": {"panel_audit": [], "visual_review": []},
            }],
        }
        result = bc.review_legacy_candidate(
            manifest, self.base / "legacy-manifest.json", "T2-C12-P029-CAND-04"
        )
        self.assertEqual(result["generation_attempt"], 4)
        self.assertFalse(result["within_generation_policy"])
        self.assertFalse(result["approval_granted"])
        self.assertIn("fora do limite v1.5", " ".join(result["informational"]))

if __name__ == "__main__":
    unittest.main(verbosity=2)
