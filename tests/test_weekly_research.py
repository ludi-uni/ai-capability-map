from email.message import Message
import unittest
from unittest.mock import Mock, patch

from scripts.weekly_research import compare, load_targets, observation, repository_advisories, ROOT, validate_baseline


def advisory(ghsa_id):
    return {"ghsa_id": ghsa_id, "updated_at": "2026-12-02T00:00:00Z", "withdrawn_at": None}


class WeeklyResearchTests(unittest.TestCase):
    def test_config_uses_registered_package_candidates(self):
        _, repositories, packages = load_targets(ROOT)
        self.assertIn("qdrant/qdrant", repositories)
        self.assertIn("docling-slim", {target["name"] for target in packages})

    def test_source_diff_omits_unavailable_result(self):
        previous = {
            "release:one": observation(True, {"tag_name": "v1"}),
            "repository_advisories:one": observation(True, {"a": {"updated": "old"}}),
        }
        current = {
            "release:one": observation(True, {"tag_name": "v2"}),
            "repository_advisories:one": observation(False, {}, error="TimeoutError"),
        }
        self.assertEqual(compare(current, previous), ([
            {"target": "release:one", "status": "changed",
             "before": {"tag_name": "v1"}, "after": {"tag_name": "v2"}},
        ], ["repository_advisories:one"]))

    def test_incomplete_snapshot_cannot_become_baseline(self):
        with self.assertRaises(ValueError):
            validate_baseline({"schema_version": 1, "observations": {"a": observation(False, {})}})

    @patch("scripts.weekly_research.github_get")
    def test_repository_pagination_keeps_earlier_page(self, get):
        path = "/repos/owner/repo/security-advisories"
        headers = Message()
        headers["Link"] = f'<https://api.github.com{path}?state=published&per_page=100&after=abc>; rel="next"'
        get.side_effect = [([advisory("GHSA-abcd-1234-efgh")], headers), TimeoutError()]
        opener = Mock()
        result = repository_advisories(path, opener)
        self.assertFalse(result["complete"])
        self.assertEqual(list(result["value"]), ["GHSA-abcd-1234-efgh"])
        get.assert_called_with(path, {"state": "published", "per_page": 100, "after": "abc"}, opener)
