import unittest
from unittest.mock import Mock
from scripts.package_audit import validate, assess

class PackageAuditTests(unittest.TestCase):
    def setUp(self):
        self.row = {"enabler_id":"e","ecosystem":"PyPI","name":"tool","role":"client","source_url":"https://example.org/docs","status":"documented_candidate"}
        self.rows = [self.row]
        self.registry = Mock(return_value={"registry_release_confirmed":True,"ecosystem":"PyPI","registry_name":"tool","registry_version":"1.0"})
        self.osv = Mock(return_value={"complete":True,"status":"no_matches_reported_unverified_target"})
    def run_audit(self):
        return assess(self.rows,"e","PyPI","tool","1.0",self.registry,self.osv)
    def test_valid(self):
        self.assertEqual(validate(self.rows,{"e"}),self.rows)
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            validate(self.rows * 2,{"e"})
    def test_missing_mapping(self):
        with self.assertRaises(ValueError):
            assess(self.rows,"other","PyPI","tool","1.0",self.registry,self.osv)
        self.registry.assert_not_called()
        self.osv.assert_not_called()
    def test_registry_failure(self):
        self.registry.return_value = {"registry_release_confirmed":False}
        self.assertEqual(self.run_audit()["status"],"registry_unconfirmed")
        self.osv.assert_not_called()
    def test_version_mismatch(self):
        self.registry.return_value["registry_version"] = "2.0"
        self.assertEqual(self.run_audit()["status"],"registry_unconfirmed")
        self.osv.assert_not_called()
    def test_complete(self):
        result = self.run_audit()
        self.assertEqual(result["status"],"provider_lookup_complete")
        self.assertNotIn("github_advisories", result)
        self.assertFalse(result["artifact_identity_verified"])
        self.assertFalse(result["enabler_identity_verified"])
        self.assertEqual(result["mapping"]["role"],"client")
        self.osv.assert_called_once_with("PyPI","tool","1.0")
    def test_incomplete(self):
        self.osv.return_value = {"complete":False,"status":"partial"}
        self.assertEqual(self.run_audit()["status"],"provider_lookup_incomplete")

    def test_both_providers_use_the_registry_confirmed_target(self):
        github = Mock(return_value={"complete": True, "status": "matches_found", "records": [{}]})

        result = assess(self.rows, "e", "PyPI", "TOOL", "1.0", self.registry, self.osv, github=github)

        self.assertEqual(result["status"], "provider_lookup_complete")
        self.assertIs(result["osv"], self.osv.return_value)
        self.assertIs(result["github_advisories"], github.return_value)
        self.osv.assert_called_once_with("PyPI", "tool", "1.0")
        github.assert_called_once_with("PyPI", "tool", "1.0")

    def test_one_incomplete_provider_keeps_the_other_result(self):
        github = Mock(return_value={"complete": True, "status": "matches_found", "records": [{}]})
        for incomplete in (self.osv, github):
            with self.subTest(provider=incomplete):
                original = incomplete.return_value
                incomplete.return_value = {"complete": False, "status": "partial", "records": [{}]}
                result = assess(self.rows, "e", "PyPI", "tool", "1.0", self.registry, self.osv, github=github)
                self.assertEqual(result["status"], "provider_lookup_incomplete")
                self.assertIs(result["osv"], self.osv.return_value)
                self.assertIs(result["github_advisories"], github.return_value)
                incomplete.return_value = original

    def test_registry_mismatch_blocks_both_providers(self):
        github = Mock()
        self.registry.return_value["registry_version"] = "2.0"

        result = assess(self.rows, "e", "PyPI", "tool", "1.0", self.registry, self.osv, github=github)

        self.assertEqual(result["status"], "registry_unconfirmed")
        self.assertIsNone(result["github_advisories"])
        self.osv.assert_not_called()
        github.assert_not_called()
