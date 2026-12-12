import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from capability_search import Catalog


ENRICHED_RELATED = {
    "C01.web-search": ("C01.information-extraction", "C02.semantic-search"),
    "C01.information-extraction": ("C01.provenance-tracing", "C11.text-recognition"),
    "C01.source-evaluation": (
        "C01.web-search", "C01.provenance-tracing", "C01.evidence-synthesis"
    ),
    "C01.provenance-tracing": ("C19.artifact-provenance",),
    "C02.document-ingestion": ("C02.indexing", "C11.text-recognition"),
    "C02.indexing": ("C02.semantic-search",),
    "C02.semantic-search": ("C02.context-assembly",),
    "C08.simulation": ("C08.behavior-modeling", "C13.validation"),
    "C09.image-editing": ("C11.visual-recognition", "C20.format-conversion"),
    "C10.browser-operation": ("C10.gui-operation", "C13.dynamic-testing"),
    "C10.command-execution": ("C22.isolation",),
    "C10.database-operation": ("C12.transformation-aggregation", "C22.authentication-authorization"),
    "C10.file-operation": ("C10.command-execution",),
    "C11.text-recognition": ("C11.visual-recognition",),
    "C13.dynamic-testing": (
        "C13.test-design", "C13.static-inspection", "C11.system-state-observation"
    ),
    "C13.independent-review": ("C13.static-inspection", "C13.dynamic-testing"),
    "C13.test-design": (
        "C04.hypothesis-formation", "C12.statistical-analysis", "C13.reproducibility"
    ),
    "C13.reproducibility": ("C13.dynamic-testing", "C19.configuration-pinning"),
    "C13.validation": ("C13.test-design", "C12.data-quality-check"),
    "C14.build": ("C20.dependency-resolution", "C14.packaging"),
    "C17.risk-management": ("C17.approval-management", "C21.preflight-check"),
    "C19.diff-retrieval": ("C19.change-tracking", "C13.static-inspection"),
    "C19.version-control": ("C19.diff-retrieval", "C19.state-restoration"),
    "C20.format-conversion": ("C02.document-ingestion", "C20.interface-conformance"),
    "C20.protocol-connection": ("C10.network-operation", "C10.api-operation"),
    "C21.pause-resume": ("C21.checkpointing", "C21.retry-control"),
    "C22.isolation": ("C10.environment-initialization", "C22.authentication-authorization"),
    # Phase 4.3d covers every remaining direct target of the preceding records.
    "C01.evidence-synthesis": ("C01.information-extraction", "C12.statistical-analysis"),
    "C02.context-assembly": ("C01.evidence-synthesis", "C01.provenance-tracing"),
    "C04.hypothesis-formation": ("C01.evidence-synthesis", "C08.behavior-modeling"),
    "C08.behavior-modeling": ("C11.system-state-observation",),
    "C10.api-operation": ("C20.interface-conformance", "C22.authentication-authorization"),
    "C10.environment-initialization": ("C19.configuration-pinning", "C20.dependency-resolution"),
    "C10.gui-operation": ("C11.visual-recognition", "C11.system-state-observation"),
    "C10.network-operation": ("C11.system-state-observation",),
    "C11.system-state-observation": ("C21.preflight-check",),
    "C11.visual-recognition": ("C01.information-extraction",),
    "C12.data-quality-check": ("C12.transformation-aggregation",),
    "C12.statistical-analysis": ("C12.data-quality-check", "C12.transformation-aggregation"),
    "C12.transformation-aggregation": ("C20.format-conversion",),
    "C13.static-inspection": ("C13.test-design",),
    "C14.packaging": ("C19.artifact-provenance", "C20.dependency-resolution"),
    "C17.approval-management": ("C21.preflight-check",),
    "C19.artifact-provenance": ("C19.version-control", "C14.build"),
    "C19.change-tracking": ("C19.version-control",),
    "C19.configuration-pinning": ("C19.version-control", "C20.dependency-resolution"),
    "C19.state-restoration": ("C21.checkpointing",),
    "C20.dependency-resolution": ("C19.artifact-provenance",),
    "C20.interface-conformance": ("C13.validation", "C13.dynamic-testing"),
    "C21.checkpointing": ("C19.configuration-pinning",),
    "C21.preflight-check": ("C22.authentication-authorization",),
    "C21.retry-control": ("C21.preflight-check", "C19.state-restoration"),
    "C22.authentication-authorization": ("C17.approval-management",),
    # Phase 4.3e: requirements and project planning.
    "C03.problem-discovery": ("C03.requirements-extraction", "C04.hypothesis-formation"),
    "C03.requirements-extraction": ("C01.information-extraction", "C03.requirements-structuring"),
    "C03.constraints-analysis": ("C03.requirements-structuring", "C06.scheduling"),
    "C03.requirements-structuring": ("C03.requirements-tracing", "C06.task-decomposition"),
    "C03.success-criteria": ("C13.test-design", "C13.validation"),
    "C03.requirements-tracing": ("C19.change-tracking", "C03.success-criteria"),
    "C06.task-decomposition": ("C06.dependency-analysis", "C06.effort-estimation"),
    "C06.dependency-analysis": ("C06.scheduling",),
    "C06.effort-estimation": ("C06.scheduling",),
    "C06.scheduling": ("C06.progress-tracking",),
    "C06.progress-tracking": ("C06.replanning", "C11.system-state-observation"),
    "C06.replanning": ("C06.scheduling", "C17.approval-management"),
    "C06.process-selection": ("C03.constraints-analysis", "C17.risk-management"),
}


class CatalogEnrichmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = Catalog(ROOT)

    def test_enriched_details(self):
        for capability_id in ENRICHED_RELATED:
            with self.subTest(capability_id=capability_id):
                detail = self.catalog.get_capability(capability_id)
                self.assertIsNotNone(detail)
                record = detail["capability"]
                self.assertTrue(record["description"].strip())
                for field in ("inputs", "outputs", "evidence_requirements", "risks"):
                    with self.subTest(field=field):
                        self.assertTrue(record[field])
                        self.assertTrue(all(value.strip() for value in record[field]))

    def test_enriched_relations_in_both_directions(self):
        for capability_id, targets in ENRICHED_RELATED.items():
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
                        self.assertNotIn(capability_id,
                                         {item["id"] for item in reverse["related"]})
