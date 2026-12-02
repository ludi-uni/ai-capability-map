import io
import json
import unittest
from email.message import Message
from unittest.mock import Mock, patch
from scripts.osv_lookup import query, target, alias_groups

class Response(io.BytesIO):
    def __init__(self, body, status=200, content_length=None):
        super().__init__(body)
        self.status = status
        self.headers = Message()
        if content_length is not None:
            self.headers["Content-Length"] = str(content_length)

    def getcode(self):
        return self.status

def response(data):
    return Response(json.dumps(data).encode())

def vuln(id="OSV-1", aliases=None, **kw):
    return {"id": id, "aliases": aliases or [], "affected": [{"package": {"name": "example", "ecosystem": "PyPI"}, "ranges": [{"type": "ECOSYSTEM", "events": [{"introduced": "0"}, {"fixed": "2.0"}]}]}], **kw}

class OSVTests(unittest.TestCase):
    def lookup(self, *pages):
        opener = Mock()
        opener.open.side_effect = [response(p) for p in pages]
        return query("PyPI", "example", "1.0", opener), opener

    def test_empty(self):
        r, _ = self.lookup({})
        self.assertTrue(r["complete"])
        self.assertEqual(r["status"], "no_matches_reported_unverified_target")
    def test_match_and_range(self):
        r, _ = self.lookup({"vulns": [vuln()]})
        self.assertEqual(r["status"], "matches_found")
        self.assertEqual(r["records"][0]["records"][0]["affected"][0]["ranges"][0]["events"][1]["fixed"], "2.0")
    def test_pagination(self):
        r, o = self.lookup({"next_page_token": "a"}, {"vulns": [vuln()]})
        self.assertTrue(r["complete"])
        self.assertEqual(r["pages"], 2)
        self.assertEqual(json.loads(o.open.call_args.args[0].data)["page_token"], "a")
    def test_transitive_alias(self):
        records = [vuln("A", ["X"]), vuln("B", ["Y"]), vuln("C", ["X", "Y"]), vuln("D")]
        self.assertEqual(alias_groups(records), [
            {"identifiers": ["A", "B", "C", "X", "Y"], "records": records[:3]},
            {"identifiers": ["D"], "records": records[3:]},
        ])
    def test_withdrawn(self):
        r, _ = self.lookup({"vulns": [vuln(withdrawn="2025-01-01T00:00:00Z")]})
        self.assertEqual(r["status"], "withdrawn_only")
    def test_future_withdrawal_remains_active(self):
        r, _ = self.lookup({"vulns": [vuln(withdrawn="2999-01-01T00:00:00Z")]})
        self.assertEqual(r["status"], "matches_found")
    def test_network_error(self):
        o = Mock()
        o.open.side_effect = TimeoutError()
        r = query("PyPI", "example", "1.0", o)
        self.assertFalse(r["complete"])
        self.assertEqual(r["status"], "unknown")
    def test_partial(self):
        o = Mock()
        o.open.side_effect = [response({"vulns": [vuln()], "next_page_token": "a"}), TimeoutError()]
        r = query("PyPI", "example", "1.0", o)
        self.assertEqual(r["status"], "partial")
        self.assertFalse(r["complete"])
    def test_repeat_token(self):
        r, _ = self.lookup({"next_page_token": "a"}, {"next_page_token": "a"})
        self.assertFalse(r["complete"])
    def test_page_limit(self):
        with patch("scripts.osv_lookup.MAX_PAGES", 1):
            r, _ = self.lookup({"next_page_token": "a"})
        self.assertFalse(r["complete"])
    def test_invalid_response(self):
        for page in [{"error": "oops"}, {"vulns": None}, {"vulns": [{"id": "X"}]}, {"next_page_token": None}, []]:
            r, _ = self.lookup(page)
            self.assertFalse(r["complete"])
            self.assertEqual(r["status"], "unknown")
    def test_invalid_target(self):
        for version in ("latest", "main", "", ">=1", "*"):
            with self.assertRaises(ValueError):
                target("PyPI", "example", version)
    def test_request(self):
        _, o = self.lookup({})
        req = o.open.call_args.args[0]
        self.assertEqual(req.full_url, "https://api.osv.dev/v1/query")
        self.assertEqual(req.get_method(), "POST")
        self.assertEqual(json.loads(req.data)["version"], "1.0")

    def test_duplicate_keys(self):
        o = Mock()
        o.open.return_value = Response(b'{"vulns":[{}],"vulns":[]}')
        self.assertFalse(query("PyPI", "example", "1.0", o)["complete"])

    def test_wrong_package(self):
        v = vuln()
        v["affected"][0]["package"]["name"] = "other"
        r, _ = self.lookup({"vulns": [v]})
        self.assertFalse(r["complete"])

    def test_pypi_normalization(self):
        v = vuln()
        v["affected"][0]["package"]["name"] = "Example"
        r, _ = self.lookup({"vulns": [v]})
        self.assertEqual(r["status"], "matches_found")

    def test_git_only_range_does_not_replace_package_identity(self):
        v = vuln()
        git = {"ranges": [{"type": "GIT", "repo": "https://example.org/repo", "events": [{"introduced": "0"}]}]}
        v["affected"].append(git)
        result, _ = self.lookup({"vulns": [v]})
        self.assertEqual(result["status"], "matches_found")
        self.assertEqual(result["records"][0]["records"][0]["affected"], v["affected"])
        result, _ = self.lookup({"vulns": [{**v, "affected": [git]}]})
        self.assertEqual(result["status"], "unknown")

    def test_osv_registry_name_equivalences(self):
        for ecosystem, name, matched_name in (
            ("NuGet", "Example", "example"),
            ("crates.io", "Example_Crate", "example-crate"),
        ):
            with self.subTest(ecosystem=ecosystem):
                v = vuln()
                v["affected"][0]["package"] = {"ecosystem": ecosystem, "name": matched_name}
                opener = Mock()
                opener.open.return_value = response({"vulns": [v]})
                self.assertEqual(query(ecosystem, name, "1.0", opener)["status"], "matches_found")

    def test_invalid_withdrawn(self):
        for value in (True, "", "not-a-date", "2026-02-30T00:00:00Z"):
            r, _ = self.lookup({"vulns": [vuln(withdrawn=value)]})
            self.assertFalse(r["complete"])

    def test_incomplete_http(self):
        import http.client
        o = Mock()
        o.open.side_effect = http.client.IncompleteRead(b"partial")
        self.assertEqual(query("PyPI", "example", "1.0", o)["status"], "unknown")

    def test_non_success_status_is_incomplete(self):
        opener = Mock()
        opener.open.return_value = Response(b"{}", status=206)
        result = query("PyPI", "example", "1.0", opener)
        self.assertEqual(result["status"], "unknown")
        self.assertFalse(result["complete"])

    def test_short_second_page_preserves_first_page(self):
        opener = Mock()
        opener.open.side_effect = [
            response({"vulns": [vuln()], "next_page_token": "second"}),
            Response(b"{}", content_length=10),
        ]
        result = query("PyPI", "example", "1.0", opener)
        self.assertEqual(result["status"], "partial")
        self.assertFalse(result["complete"])
        self.assertEqual(result["pages"], 1)
        self.assertEqual(result["records"][0]["identifiers"], ["OSV-1"])

    def test_record_limit(self):
        with patch("scripts.osv_lookup.MAX_RECORDS", 1):
            r, _ = self.lookup({"vulns": [vuln("A"), vuln("B")]})
        self.assertFalse(r["complete"])

    def test_alias_limit(self):
        with patch("scripts.osv_lookup.MAX_ALIASES", 1):
            r, _ = self.lookup({"vulns": [vuln("A", ["X", "Y"])]})
        self.assertFalse(r["complete"])

    def test_unverified_identity(self):
        r, _ = self.lookup({})
        self.assertFalse(r["artifact_identity_verified"])
