import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from capability_search import Catalog


PILOT_RELATED = {
    "C01.web-search": ("C01.information-extraction", "C02.semantic-search"),
    "C01.information-extraction": ("C01.provenance-tracing", "C11.text-recognition"),
    "C02.document-ingestion": ("C02.indexing", "C11.text-recognition"),
    "C02.indexing": ("C02.semantic-search",),
    "C02.semantic-search": ("C02.context-assembly",),
    "C10.browser-operation": ("C10.gui-operation", "C13.dynamic-testing"),
    "C10.command-execution": ("C22.isolation",),
    "C10.file-operation": ("C10.command-execution",),
    "C11.text-recognition": ("C11.visual-recognition",),
    "C13.dynamic-testing": (
        "C13.test-design", "C13.static-inspection", "C11.system-state-observation"
    ),
    "C13.independent-review": ("C13.static-inspection", "C13.dynamic-testing"),
    "C22.isolation": ("C10.environment-initialization", "C22.authentication-authorization"),
}


class CatalogEnrichmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = Catalog(ROOT)

    def test_pilot_details(self):
        for capability_id in PILOT_RELATED:
            with self.subTest(capability_id=capability_id):
                detail = self.catalog.get_capability(capability_id)
                self.assertIsNotNone(detail)
                record = detail["capability"]
                self.assertTrue(record["description"].strip())
                for field in ("inputs", "outputs", "evidence_requirements", "risks"):
                    with self.subTest(field=field):
                        self.assertTrue(record[field])
                        self.assertTrue(all(value.strip() for value in record[field]))

    def test_pilot_relations_in_both_directions(self):
        for capability_id, targets in PILOT_RELATED.items():
            with self.subTest(capability_id=capability_id):
                relations = self.catalog.get_capability_relations(capability_id)
                parent_id = capability_id.split(".")[0]
                self.assertEqual(relations["parent"]["id"], parent_id)
                parent = self.catalog.get_capability_relations(parent_id)
                self.assertIn(capability_id, {edge["id"] for edge in parent["children"]})
                self.assertEqual(relations["requires"], [])
                self.assertIn("requires_ids", relations["recorded_fields"])
                self.assertCountEqual(
                    [edge["id"] for edge in relations["related"]], targets)
                for edge in relations["related"]:
                    with self.subTest(target=edge["id"]):
                        self.assertEqual(edge["capability"]["id"], edge["id"])
                        reverse = self.catalog.get_capability_relations(edge["id"])
                        reverse_records = {
                            item["id"]: item["capability"] for item in reverse["related_from"]
                        }
                        self.assertEqual(reverse_records[capability_id]["id"], capability_id)
                        self.assertNotIn(capability_id,
                                         {item["id"] for item in reverse["required_by"]})
