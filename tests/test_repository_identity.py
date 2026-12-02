import unittest
from scripts.repository_identity import normalize, validate_registry, match

class IdentityTests(unittest.TestCase):
    def setUp(self):
        self.row = {"repository":"Owner/Tool","repository_id":42,"enabler_id":"enabler.example.tool","source_url":"https://api.github.com/repos/Owner/Tool"}
        self.rows = [self.row]
    def test_case_insensitive(self):
        self.assertEqual(match(self.rows,"owner/tool",42)["status"],"existing")
    def test_rename(self):
        self.assertEqual(match(self.rows,"other/new",42)["status"],"renamed_or_transferred")
    def test_conflict(self):
        self.assertEqual(match(self.rows,"owner/tool",43)["status"],"conflict")
    def test_name_only(self):
        self.assertEqual(match(self.rows,"owner/tool")["status"],"name_match_unconfirmed")
    def test_unmatched(self):
        self.assertEqual(match(self.rows,"other/new",43)["status"],"unmatched")
    def test_duplicate(self):
        with self.assertRaises(ValueError):
            validate_registry(self.rows * 2, {"enabler.example.tool"})
    def test_unknown_enabler(self):
        with self.assertRaises(ValueError):
            validate_registry(self.rows, set())
    def test_invalid(self):
        with self.assertRaises(ValueError):
            normalize("https://github.com/owner/tool")
