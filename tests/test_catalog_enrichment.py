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
    # Phase 4.3f: discovery
    "C01.literature-search": ("C01.source-evaluation",),
    "C01.market-research": ("C01.evidence-synthesis",),
    "C01.patent-search": ("C02.information-classification",),
    "C02.information-classification": ("C02.indexing",),
    "C02.knowledge-relations": ("C02.information-classification",),
    "C02.long-term-memory": ("C02.context-assembly",),
    "C04.alternative-generation": ("C05.feasibility-assessment",),
    "C04.concept-formation": ("C04.ideation",),
    "C04.concept-planning": ("C06.task-decomposition",),
    "C04.cross-domain-combination": ("C04.concept-formation",),
    "C04.ideation": ("C04.alternative-generation",),
    "C04.value-proposition": ("C03.problem-discovery",),
    "C05.cost-benefit-analysis": ("C05.uncertainty-assessment",),
    "C05.feasibility-assessment": ("C03.constraints-analysis",),
    "C05.multi-criteria-evaluation": ("C03.success-criteria",),
    "C05.prioritization": ("C06.scheduling",),
    "C05.strategy-tradeoff": ("C05.multi-criteria-evaluation",),
    "C05.uncertainty-assessment": ("C12.statistical-analysis",),
    # Phase 4.3f: lifecycle
    "C14.artifact-export": ("C14.packaging", "C19.artifact-provenance"),
    "C14.delivery-confirmation": ("C14.publication", "C13.validation"),
    "C14.deployment": ("C10.environment-initialization", "C15.monitoring"),
    "C14.migration": ("C15.backup", "C20.format-conversion"),
    "C14.publication": ("C14.packaging", "C19.artifact-provenance"),
    "C15.backup": ("C19.artifact-provenance", "C19.state-restoration"),
    "C15.fault-diagnosis": ("C15.monitoring", "C13.dynamic-testing"),
    "C15.maintenance": ("C19.change-tracking", "C13.validation"),
    "C15.monitoring": ("C11.system-state-observation", "C13.dynamic-testing"),
    "C15.optimization": ("C12.statistical-analysis", "C13.validation"),
    "C15.recovery": ("C19.state-restoration", "C14.deployment"),
    "C15.retirement": ("C14.migration", "C19.artifact-provenance"),
    "C20.component-integration": ("C20.interface-conformance", "C13.dynamic-testing"),
    "C20.system-integration": ("C20.component-integration", "C20.protocol-connection"),
    # Phase 4.3f: resources
    "C07.budget-management": ("C07.cost-measurement",),
    "C07.capacity-planning": ("C07.resource-allocation",),
    "C07.cost-measurement": ("C12.transformation-aggregation",),
    "C07.environmental-impact": ("C12.data-quality-check",),
    "C07.procurement": ("C03.requirements-structuring",),
    "C07.resource-allocation": ("C06.scheduling",),
    "C23.customer-engagement": ("C23.customer-understanding",),
    "C23.customer-understanding": ("C03.problem-discovery",),
    "C23.marketing": ("C23.value-communication",),
    "C23.sales-support": ("C04.value-proposition",),
    "C23.segmentation": ("C01.market-research",),
    "C23.value-communication": ("C23.segmentation",),
    # Phase 4.3f: creation
    "C08.architecture-design": ("C03.requirements-structuring",),
    "C08.functional-decomposition": ("C06.task-decomposition",),
    "C08.interface-design": ("C20.interface-conformance",),
    "C08.mathematical-modeling": ("C13.validation",),
    "C08.spatial-design": ("C09.3d-modeling",),
    "C08.ux-design": ("C13.validation",),
    "C09.3d-modeling": ("C20.format-conversion",),
    "C09.audio-editing": ("C20.format-conversion",),
    "C09.circuit-data-generation": ("C20.interface-conformance",),
    "C09.code-editing": ("C13.static-inspection",),
    "C09.document-editing": ("C20.format-conversion",),
    "C09.physical-manufacturing": ("C08.spatial-design",),
    "C09.structured-data-generation": ("C12.data-quality-check",),
    "C09.video-editing": ("C20.format-conversion",),
    "C09.avatar-animation": ("C09.3d-modeling", "C09.video-editing", "C20.format-conversion"),
    "C10.device-operation": ("C11.system-state-observation",),
    # Phase 4.3f: analysis
    "C11.event-detection": ("C11.system-state-observation",),
    "C11.performance-measurement": ("C13.test-design",),
    "C11.physical-measurement": ("C12.data-quality-check",),
    "C11.speech-recognition": ("C01.information-extraction",),
    "C12.data-preprocessing": ("C12.data-quality-check",),
    "C12.exploratory-analysis": ("C04.hypothesis-formation",),
    "C12.numerical-computation": ("C13.reproducibility",),
    "C12.prediction-causal-analysis": ("C12.statistical-analysis",),
    "C12.visualization": ("C12.exploratory-analysis",),
    "C13.formal-verification": ("C03.requirements-structuring",),
    "C13.integration-testing": ("C20.interface-conformance",),
    "C13.performance-evaluation": ("C11.performance-measurement",),
    # Phase 4.3f: collaboration
    "C16.collaborative-editing": ("C13.validation",),
    "C16.communication": ("C03.requirements-extraction",),
    "C16.delegation": ("C06.task-decomposition",),
    "C16.education": ("C13.validation",),
    "C16.reporting": ("C19.artifact-provenance",),
    "C16.stakeholder-coordination": ("C03.requirements-structuring",),
    "C16.translation": ("C13.independent-review",),
    "C18.capability-discovery": ("C01.source-evaluation",),
    "C18.failure-analysis": ("C18.gap-diagnosis", "C19.change-tracking"),
    "C18.feedback-collection": ("C12.data-quality-check",),
    "C18.gap-diagnosis": ("C13.validation",),
    "C18.knowledge-update": ("C01.source-evaluation", "C19.change-tracking"),
    "C18.procedure-improvement": ("C05.feasibility-assessment", "C13.validation"),
    "C18.self-assessment": ("C13.independent-review",),
    # Phase 4.3f: oversight
    "C17.audit-trail": ("C16.reporting",),
    "C17.exception-management": ("C18.failure-analysis",),
    "C17.legal-contract-ip": ("C16.stakeholder-coordination",),
    "C17.policy-management": ("C16.stakeholder-coordination",),
    "C17.role-management": ("C16.delegation",),
    "C21.cancellation": ("C21.execution-state",),
    "C21.constraint-maintenance": ("C21.execution-state",),
    "C21.execution-state": ("C21.result-collection",),
    "C21.parallel-execution": ("C21.result-collection",),
    "C21.result-collection": ("C16.reporting",),
    # Phase 4.3f: safety
    "C22.incident-containment": ("C15.recovery",),
    "C22.privacy-protection": ("C02.long-term-memory",),
    "C22.secret-management": ("C22.authentication-authorization",),
    "C22.unsafe-operation-prevention": ("C17.approval-management",),
    "C22.vulnerability-scanning": ("C17.risk-management",),
}


class CatalogEnrichmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog = Catalog(ROOT)

    def test_all_general_capabilities_have_reviewed_definitions(self):
        general = {key for key, record in self.catalog.capabilities.items() if record["level"] == 2}
        self.assertEqual(set(ENRICHED_RELATED), general)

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
                self.assertIn("related_ids", relations["recorded_fields"])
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
