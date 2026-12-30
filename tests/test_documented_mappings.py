"""Check the provenance and limits of the third batch.

The batch was registered documentation-only (E1); on 2026-12-30 the
Capability Scout verification upgraded most records to E2/E3, so the
level assertions below accept E1-E3 instead of pinning E1.
"""
from pathlib import Path
import subprocess
import sys
import unittest

from scripts.capability_search import Catalog, load_records


ROOT = Path(__file__).resolve().parents[1]


class DocumentedMappingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = Catalog(ROOT)
        cls.sources = load_records(ROOT, "sources")
        cls.batch = [
            (cid, match)
            for cid, matches in cls.catalog.assessments.items()
            for match in matches if ".batch03." in match["assessment"]["id"]
        ]

    def test_batch_covers_distinct_general_capabilities(self):
        ids = [cid for cid, _ in self.batch]
        self.assertEqual(len(ids), 149)
        self.assertEqual(len(ids), len(set(ids)))
        general = {key for key, item in self.catalog.capabilities.items() if item["level"] == 2}
        self.assertEqual(general, set(self.catalog.assessments))

    def test_each_mapping_has_its_own_scoped_claim(self):
        evidence_ids = set()
        for cid, match in self.batch:
            with self.subTest(capability=cid):
                assessment = match["assessment"]
                self.assertEqual(assessment["status"], "draft")
                self.assertEqual(assessment["outcome"], "not_tested")
                self.assertEqual(assessment["outcome_evidence_ids"], [])
                self.assertFalse(assessment["ratings"])
                self.assertGreaterEqual(len(assessment["conditions"]), 2)
                self.assertEqual(len(match["evidence"]), 1)
                evidence = match["evidence"][0]
                self.assertNotIn(evidence["id"], evidence_ids)
                evidence_ids.add(evidence["id"])
                self.assertEqual(assessment["support_evidence_ids"], [evidence["id"]])
                self.assertIn(evidence["level"], ("E1", "E2", "E3"))
                if evidence["level"] == "E3":
                    self.assertTrue(evidence["execution_record"].strip())
                self.assertEqual(evidence["subject"], "capability-support")
                self.assertTrue(evidence["claim"].strip())
                for key in ("capability_id", "enabler_id", "conditions", "checked_at", "tool_version"):
                    self.assertEqual(evidence[key], assessment[key])
                self.assertTrue(evidence["source_ids"])
                for sid in evidence["source_ids"]:
                    self.assertIn(sid, match["enabler"]["source_ids"])
                    source = self.sources[sid]
                    self.assertEqual(source["usage"], "reference-only")
                    self.assertEqual(source["redistribution"], "unknown")
                    self.assertTrue(source["url"].startswith("https://"))
                    self.assertLessEqual(source["checked_at"], evidence["checked_at"])

    def test_roles_are_searchable_without_implying_execution(self):
        for query, cid, eid, role in (
            ("OCR Tesseract", "C11.text-recognition", "enabler.tesseract-ocr.tesseract", "executor"),
            ("WBS NASA", "C06.task-decomposition", "enabler.nasa.wbs-handbook", "procedure"),
            ("Gherkin 試験設計", "C13.test-design", "enabler.cucumber.gherkin", "knowledge"),
        ):
            with self.subTest(query=query):
                rows = self.catalog.search(query, min_support="E1", enabler_type=role, outcome="not_tested")
                self.assertIn((cid, eid), {
                    (row["capability"]["id"], m["enabler"]["id"])
                    for row in rows for m in row["matches"]
                })
                self.assertEqual(self.catalog.search(query, min_support="E4"), [])
                self.assertEqual(self.catalog.search(query, outcome="pass"), [])
                if role != "executor":
                    self.assertEqual(self.catalog.search(query, enabler_type="executor"), [])

    def test_cli_shows_reference_role_alongside_evidence_and_outcome(self):
        output = subprocess.check_output(
            [sys.executable, str(ROOT / "scripts" / "search.py"), "WBS NASA"],
            encoding="utf-8",
        )
        line = next(line for line in output.splitlines() if "enabler.nasa.wbs-handbook" in line)
        for field in ("type: procedure", "support: E2", "outcome: not_tested"):
            self.assertIn(field, line)
