"""Synthetic fixtures only: no real product claims."""
import copy
import json
import shutil
import tempfile
import unittest
from unittest import mock
from pathlib import Path
from jsonschema import FormatChecker
from scripts.validate import validate, KINDS

ROOT = Path(__file__).resolve().parents[1]
BASE = {"schema_version": "0.1.0", "status": "draft"}
def rec(id, **fields):
    return {**BASE, "id": id, **fields}

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        shutil.copytree(ROOT / "schemas", self.root / "schemas")
        self.records = {
            "capabilities": [rec("C10", name={"ja":"操作"}, level=1, parent_id=None),
                             rec("C10.example", name={"ja":"例"}, level=2, parent_id="C10")],
            "domains": [rec("D01", name={"ja":"例"}, parent_id=None)],
            "enablers": [rec("enabler.example.tool", name={"ja":"架空"}, types=["executor"], source_ids=["source.example"])],
            "knowledge": [rec("knowledge.example", name={"ja":"架空"})],
            "sources": [rec("source.example", name={"ja":"架空"}, url="https://example.invalid/",
                            checked_at="2026-12-01", version=None, license=None,
                            usage="reference-only", redistribution="unknown")],
            "evidence": [rec("evidence.example", enabler_id="enabler.example.tool",
                             capability_id="C10.example", subject="A01", claim="Synthetic fixture",
                             level="E1", source_ids=["source.example"], tool_version=None,
                             checked_at="2026-12-01", conditions=[])],
            "assessments": [rec("assessment.example", enabler_id="enabler.example.tool",
                                capability_id="C10.example",
                                domain_scope={"type":"cross-domain","domain_ids":[]},
                                ratings={"A01":{"value":3,"evidence_ids":["evidence.example"]}},
                                outcome="not_tested", outcome_evidence_ids=[], tool_version=None,
                                checked_at="2026-12-01", conditions=[])]
        }
        support = copy.deepcopy(self.records["evidence"][0])
        support.update(id="evidence.support", subject="capability-support")
        self.records["evidence"].append(support)
        self.records["assessments"][0]["support_evidence_ids"] = ["evidence.support"]
    def run_catalog(self):
        for kind, records in self.records.items():
            folder = self.root / "data" / kind
            folder.mkdir(parents=True, exist_ok=True)
            for record in records:
                (folder / (record["id"] + ".json")).write_text(json.dumps(record), encoding="utf-8")
        return validate(self.root)
    def test_all_seven_entities(self):
        self.assertEqual(self.run_catalog(), [])
    def test_repository_catalog(self):
        self.assertEqual(validate(ROOT), [])
    def test_missing_reference(self):
        self.records["assessments"][0]["capability_id"] = "C10.missing"
        self.assertTrue(self.run_catalog())
    def test_parent_mismatch(self):
        self.records["capabilities"][1]["parent_id"] = None
        self.assertTrue(self.run_catalog())
    def test_invalid_depth(self):
        self.records["capabilities"][1]["level"] = 3
        self.assertTrue(self.run_catalog())
    def test_numeric_without_evidence(self):
        self.records["assessments"][0]["ratings"]["A01"]["evidence_ids"] = []
        self.assertTrue(self.run_catalog())
    def test_na_without_reason(self):
        self.records["assessments"][0]["ratings"]["A01"]["value"] = "not_applicable"
        self.assertTrue(self.run_catalog())
    def test_specific_without_domain(self):
        self.records["assessments"][0]["domain_scope"]["type"] = "specific"
        self.assertTrue(self.run_catalog())
    def test_e3_without_execution(self):
        self.records["evidence"][0]["level"] = "E3"
        self.assertTrue(self.run_catalog())
    def test_e4_without_verification(self):
        e = self.records["evidence"][0]
        e.update(level="E4", tool_version="1", conditions=["fixture"], execution_record="fixture")
        self.assertTrue(self.run_catalog())
    def test_e5_without_reproduction(self):
        e = self.records["evidence"][0]
        e.update(level="E5", tool_version="1", conditions=["fixture"], execution_record="fixture",
                 success_criteria="fixture", verification_result="fixture")
        self.assertTrue(self.run_catalog())
    def test_wrong_evidence_subject(self):
        self.records["evidence"][0]["subject"] = "A02"
        self.assertTrue(self.run_catalog())
    def test_wrong_evidence_version(self):
        self.records["evidence"][0]["tool_version"] = "other"
        self.assertTrue(self.run_catalog())
    def test_wrong_evidence_conditions(self):
        self.records["evidence"][0]["conditions"] = ["other"]
        self.assertTrue(self.run_catalog())
    def test_e0_numeric(self):
        self.records["evidence"][0]["level"] = "E0"
        self.assertTrue(self.run_catalog())

    def test_integral_float_rating_requires_e1_evidence(self):
        self.records["assessments"][0]["ratings"]["A01"]["value"] = 3.0
        self.records["evidence"][0]["level"] = "E0"
        self.assertTrue(self.run_catalog())

    def test_zero_float_rating_accepts_e1_evidence(self):
        self.records["assessments"][0]["ratings"]["A01"]["value"] = 0.0
        self.assertEqual(self.run_catalog(), [])
    def test_outcome_requires_verification(self):
        a = self.records["assessments"][0]
        a.update(outcome="pass", outcome_evidence_ids=["evidence.example"])
        self.records["evidence"][0]["subject"] = "outcome"
        a["ratings"] = {}
        self.assertTrue(self.run_catalog())
    def test_unlicensed_redistribution(self):
        self.records["sources"][0]["usage"] = "redistributed"
        self.assertTrue(self.run_catalog())
    def test_invalid_date(self):
        self.records["sources"][0]["checked_at"] = "2026-02-30"
        self.assertTrue(self.run_catalog())

    def test_invalid_source_url(self):
        self.records["sources"][0]["url"] = "not a URI"
        self.assertTrue(self.run_catalog())

    def test_invalid_enabler_homepage(self):
        self.records["enablers"][0]["homepage"] = "not a URI"
        self.assertTrue(self.run_catalog())

    def test_missing_uri_format_checker_is_reported(self):
        with mock.patch("scripts.validate.FormatChecker", return_value=FormatChecker(formats=[])):
            self.assertEqual(self.run_catalog(), [
                "URI format checker unavailable; install requirements-dev.txt (rfc3986-validator)."])
    def test_dependency_cycle(self):
        self.records["capabilities"][0]["requires_ids"] = ["C10.example"]
        self.records["capabilities"][1]["requires_ids"] = ["C10"]
        self.assertTrue(self.run_catalog())

    def test_missing_support_evidence(self):
        self.records["assessments"][0]["support_evidence_ids"] = []
        self.assertTrue(self.run_catalog())
    def test_wrong_support_subject(self):
        self.records["assessments"][0]["support_evidence_ids"] = ["evidence.example"]
        self.assertTrue(self.run_catalog())

if __name__ == "__main__":
    unittest.main()
