import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from capability_search import Catalog


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for kind in ("capabilities", "assessments", "enablers", "evidence"):
            (self.root / "data" / kind).mkdir(parents=True)
        self.put("capabilities", {"id": "C10.browser", "name": {"ja": "ブラウザ操作", "en": "Browser operation"}, "description": "Navigate pages", "status": "draft"})
        self.put("capabilities", {"id": "C11.other", "name": {"ja": "別能力"}, "description": "Browser related", "status": "draft"})
        self.put("enablers", {"id": "enabler.test", "name": {"ja": "Test"}, "types": ["executor"]})
        self.put("evidence", {"id": "evidence.test", "level": "E1"})
        self.put("assessments", {"id": "assessment.test", "capability_id": "C10.browser", "enabler_id": "enabler.test", "support_evidence_ids": ["evidence.test"], "outcome_evidence_ids": [], "outcome": "not_tested"})

    def put(self, kind, record):
        (self.root / "data" / kind / (record["id"] + ".json")).write_text(
            json.dumps(record), encoding="utf-8")

    def test_search_and_join(self):
        catalog = Catalog(self.root)
        results = catalog.search("ＢＲＯＷＳＥＲ")
        self.assertEqual([r["capability"]["id"] for r in results], ["C10.browser", "C11.other"])
        match = results[0]["matches"][0]
        self.assertEqual(match["enabler"]["id"], "enabler.test")
        self.assertEqual(match["evidence"][0]["level"], "E1")
        self.assertEqual(match["assessment"]["outcome"], "not_tested")
        self.assertEqual(results[1]["matches"], [])
        self.assertEqual(len(catalog.search("ブラウザ")), 1)
        self.assertEqual(len(catalog.search("navigate pages")), 1)
        self.assertEqual(len(catalog.search("C10.browser")), 1)
        self.assertEqual(catalog.search("missing"), [])
        with self.assertRaises(ValueError):
            catalog.search(" ")

    def test_filters(self):
        self.put("evidence", {"id": "evidence.outcome", "level": "E5"})
        self.put("assessments", {"id": "assessment.test", "capability_id": "C10.browser",
                 "enabler_id": "enabler.test", "support_evidence_ids": ["evidence.test"],
                 "outcome_evidence_ids": ["evidence.outcome"], "outcome": "not_tested"})
        catalog = Catalog(self.root)
        self.assertEqual(len(catalog.search("browser", min_support="E1",
                         outcome="not_tested", enabler_type="executor")), 1)
        self.assertEqual(catalog.search("browser", min_support="E2"), [])
        self.assertEqual(catalog.search("browser", outcome="pass"), [])
        self.assertEqual(catalog.search("browser", enabler_type="connector"), [])
        self.assertEqual(len(catalog.search("browser")), 2)
        with self.assertRaises(ValueError):
            catalog.search("browser", min_support="E6")

    def test_cli(self):
        proc = subprocess.run([sys.executable, str(SCRIPTS / "search.py"),
                               "--root", str(self.root), "--format", "json", "--min-support", "E1", "C10.browser"],
                              capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(proc.stdout)["results"][0]["capability"]["id"], "C10.browser")

    def test_real_catalog(self):
        catalog = Catalog(SCRIPTS.parent)
        self.assertTrue(catalog.search("C10"))

    def test_shared_discovery(self):
        catalog = Catalog(SCRIPTS.parent)
        for query, ids in (
            ("PDF", {"C02.document-ingestion", "C11.text-recognition"}),
            ("OCR", {"C11.text-recognition"}),
            ("ベクトル検索", {"C02.semantic-search"}),
            ("埋め込み", {"C02.semantic-search"}),
            ("vector", {"C02.semantic-search"}),
            ("vector search", {"C02.semantic-search"}),
            ("vector-search", {"C02.semantic-search"}),
            ("Playwright", {"C10.browser-operation"}),
        ):
            with self.subTest(query=query):
                results = catalog.search(query)
                self.assertTrue(ids <= {r["capability"]["id"] for r in results})
        results = catalog.search("OCR")
        record = next(r for r in results if r["capability"]["id"] == "C11.text-recognition")
        self.assertEqual(record["matches"], catalog.assessments.get("C11.text-recognition", []))
        self.assertEqual(catalog.search("no-such-capability-9f44"), [])

    def test_exact_details_and_relations(self):
        self.put("capabilities", {"id": "C10", "name": {"ja": "操作"}, "parent_id": None})
        self.put("capabilities", {"id": "C10.browser", "name": {"ja": "ブラウザ操作"},
                 "parent_id": "C10", "related_ids": ["C11.other"], "requires_ids": ["C11.other"]})
        self.put("enablers", {"id": "enabler.unmapped", "name": {"ja": "Unmapped"}})
        catalog = Catalog(self.root)
        detail = catalog.get_capability("C10.browser")
        self.assertEqual(detail["capability"]["id"], "C10.browser")
        self.assertEqual(detail["matches"][0]["enabler"]["id"], "enabler.test")
        self.assertIsNone(catalog.get_capability("C10.brow"))
        self.assertEqual(catalog.get_enabler("enabler.test")["matches"][0]["capability"]["id"], "C10.browser")
        self.assertEqual(catalog.get_enabler("enabler.unmapped")["matches"], [])
        self.assertIsNone(catalog.get_enabler("unknown"))
        rel = catalog.get_capability_relations("C10.browser")
        self.assertEqual(rel["parent"]["id"], "C10")
        self.assertEqual([x["id"] for x in rel["requires"]], ["C11.other"])
        self.assertEqual([x["id"] for x in rel["related"]], ["C11.other"])
        self.assertEqual(rel["children"], [])
        root = catalog.get_capability_relations("C10")
        self.assertEqual([x["id"] for x in root["children"]], ["C10.browser"])
        self.assertEqual(root["requires"], [])
        reverse = catalog.get_capability_relations("C11.other")
        self.assertEqual([x["id"] for x in reverse["required_by"]], ["C10.browser"])
        self.assertEqual([x["id"] for x in reverse["related_from"]], ["C10.browser"])
        self.assertNotIn("requires_ids", reverse["recorded_fields"])
        self.assertIsNone(catalog.get_capability_relations("unknown"))
