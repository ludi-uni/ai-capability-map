import json
import unittest
from email.message import Message
from unittest.mock import MagicMock
from scripts.github_advisories import query

def opener(data, link=None):
    o = MagicMock()
    r = o.open.return_value.__enter__.return_value
    r.getcode.return_value = 200
    r.read.return_value = json.dumps(data).encode()
    r.headers = Message()
    if link:
        r.headers["Link"] = link
    return o

def advisory():
    return {"ghsa_id":"GHSA-abcd-1234-efgh","type":"reviewed","withdrawn_at":None,
            "vulnerabilities":[{"package":{"ecosystem":"pip","name":"tool"},"vulnerable_version_range":"<2","first_patched_version":"2"}]}

class GitHubAdvisoryTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(query("PyPI","tool","1.0",opener([]))["status"],"no_matches_reported_unverified_target")
    def test_positive(self):
        self.assertEqual(query("PyPI","tool","1.0",opener([advisory()]))["status"],"matches_found")
    def test_wrong_scope(self):
        a = advisory()
        a["type"] = "malware"
        self.assertFalse(query("PyPI","tool","1.0",opener([a]))["complete"])
    def test_wrong_package(self):
        a = advisory()
        a["vulnerabilities"][0]["package"]["name"] = "other"
        self.assertFalse(query("PyPI","tool","1.0",opener([a]))["complete"])
    def test_bad_pagination(self):
        o = opener([advisory()],'<https://example.org/advisories>; rel="next"')
        self.assertEqual(query("PyPI","tool","1.0",o)["status"],"partial")
        self.assertEqual(o.open.call_count,1)
    def test_timeout(self):
        o = MagicMock()
        o.open.side_effect = TimeoutError()
        self.assertEqual(query("PyPI","tool","1.0",o)["status"],"unknown")
    def test_short_body_is_incomplete(self):
        o = opener([])
        o.open.return_value.__enter__.return_value.headers["Content-Length"] = "20"
        self.assertFalse(query("PyPI", "tool", "1.0", o)["complete"])
    def test_repeated_cursor(self):
        link = '<https://api.github.com/advisories?ecosystem=pip&affects=tool%401.0&type=reviewed&per_page=100&after=x>; rel="next"'
        o = opener([advisory()],link)
        self.assertFalse(query("PyPI","tool","1.0",o)["complete"])
        self.assertEqual(o.open.call_count,2)

    def test_later_link_header_supplies_next_cursor(self):
        o = opener([])
        headers = o.open.return_value.__enter__.return_value.headers
        headers["Link"] = '<https://api.github.com/advisories?before=a>; rel="prev"'
        headers["Link"] = '<https://api.github.com/advisories?ecosystem=pip&affects=tool%401.0&type=reviewed&per_page=100&after=x>; rel="next"'
        o.open.side_effect = [o.open.return_value, opener([advisory()]).open.return_value]
        result = query("PyPI", "tool", "1.0", o)
        self.assertTrue(result["complete"])
        self.assertEqual(result["records"], [advisory()])
        self.assertEqual(o.open.call_count, 2)
        self.assertIn("after=x", o.open.call_args.args[0].full_url)

    def test_malformed_part_of_combined_link_cannot_mean_no_matches(self):
        o = opener([], '<https://api.github.com/advisories?before=a>; rel="prev", broken; rel=next')
        result = query("PyPI", "tool", "1.0", o)
        self.assertFalse(result["complete"])
        self.assertEqual(o.open.call_count, 1)

    def test_malformed_later_link_header_stops_after_first_page(self):
        o = opener([advisory()])
        headers = o.open.return_value.__enter__.return_value.headers
        headers["Link"] = '<https://api.github.com/advisories?before=a>; rel="prev"'
        headers["Link"] = 'not a link'
        result = query("PyPI", "tool", "1.0", o)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["records"], [advisory()])
        self.assertEqual(o.open.call_count, 1)

    def test_duplicate_next_link_headers_stop_after_first_page(self):
        o = opener([advisory()])
        headers = o.open.return_value.__enter__.return_value.headers
        headers["Link"] = '<https://api.github.com/advisories?ecosystem=pip&affects=tool%401.0&type=reviewed&per_page=100&after=x>; rel="next"'
        headers["Link"] = '<https://api.github.com/advisories?ecosystem=pip&affects=tool%401.0&type=reviewed&per_page=100&after=y>; rel="next"'
        result = query("PyPI", "tool", "1.0", o)
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["records"], [advisory()])
        self.assertEqual(o.open.call_count, 1)
