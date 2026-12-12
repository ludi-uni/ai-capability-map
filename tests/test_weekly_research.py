from email.message import Message
import io
import json
import unittest
from unittest.mock import Mock, patch

from scripts.weekly_research import compare, load_targets, main, observation, repository_advisories, ROOT, validate_baseline


def advisory(ghsa_id):
    return {"ghsa_id": ghsa_id, "updated_at": "2026-12-02T00:00:00Z", "withdrawn_at": None}


class WeeklyResearchTests(unittest.TestCase):
    @patch("sys.argv", ["weekly_research.py"])
    @patch("scripts.weekly_research.load_targets", return_value=([], ["owner/repo"], []))
    @patch("scripts.weekly_research.observe_repository")
    def test_redirected_snapshot_round_trips(self, observe, _targets):
        observations = {"release:owner/repo": observation(True, {"tag_name": "日本語版"})}
        observe.return_value = observations
        raw = io.BytesIO()
        with io.TextIOWrapper(raw, encoding="cp932", write_through=True) as output:
            with patch("sys.stdout", output):
                self.assertEqual(main(), 0)
            snapshot = json.loads(raw.getvalue().decode("utf-8"))
        self.assertEqual(validate_baseline(snapshot), observations)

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

    def test_baseline_rejects_bool_version_and_complete_observation_error(self):
        valid = {"schema_version": 1, "observations": {"a": observation(True, {})}}
        for invalid in (
            {**valid, "schema_version": True},
            {**valid, "observations": {"a": observation(True, {}, error="TimeoutError")}},
        ):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    validate_baseline(invalid)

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
