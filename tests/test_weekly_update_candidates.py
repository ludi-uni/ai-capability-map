import unittest

from scripts.weekly_research import observation
from scripts.weekly_update_candidates import render


def snapshot(observations, day):
    return {"schema_version": 1, "checked_at": f"2026-12-{day:02d}T00:00:00+00:00",
            "observations": observations}


class WeeklyUpdateCandidateTests(unittest.TestCase):
    def test_diff_uses_observations_and_shows_only_changed_fields(self):
        target = "release:owner/repo"
        first = snapshot({target: observation(True, {"tag_name": "v1", "published_at": "same"})}, 1)
        second = snapshot({target: observation(True, {"tag_name": "v2", "published_at": "same"})}, 2)
        second["changes"] = [{"target": "fabricated"}]
        draft, incomplete = render(first, second)
        self.assertFalse(incomplete)
        self.assertIn("更新候補 **1件**", draft)
        self.assertIn("https://github.com/owner/repo/releases", draft)
        self.assertIn('"before": "v1"', draft)
        self.assertIn('"after": "v2"', draft)
        self.assertNotIn("published_at", draft)
        self.assertNotIn("fabricated", draft)

    def test_unchanged_advisory_is_omitted_and_failed_lookup_is_separate(self):
        target = "osv:PyPI:example:1.0"
        unavailable = "registry:npm:@team/sdk:1.0.0"
        original = {"status": "matches_found", "advisories": {"stable": {}, "old": {}}}
        current = {"status": "matches_found", "advisories": {"stable": {}, "new": {}}}
        first = snapshot({target: observation(True, original), unavailable: observation(True, {})}, 1)
        second = snapshot({target: observation(True, current), unavailable: observation(False, None)}, 2)
        draft, incomplete = render(first, second)
        self.assertTrue(incomplete)
        self.assertIn("更新候補 **1件**、未確認 **1件**", draft)
        self.assertIn('"old"', draft)
        self.assertIn('"new"', draft)
        self.assertNotIn('"stable"', draft)
        self.assertIn("## 未確認", draft)
        self.assertIn(unavailable, draft.split("## 未確認")[1])

    def test_removed_target_reports_tracking_change(self):
        kept = "release:owner/kept"
        removed = "release:owner/removed"
        first = snapshot({kept: observation(True, {}), removed: observation(True, {})}, 1)
        second = snapshot({kept: observation(True, {})}, 2)
        draft, incomplete = render(first, second)
        self.assertFalse(incomplete)
        self.assertIn("今回の対象一覧から外れた", draft)

    def test_invalid_targets_and_reversed_snapshots_fail(self):
        good = snapshot({"release:owner/repo": observation(True, {})}, 1)
        bad = snapshot({"release:owner/..": observation(True, {})}, 2)
        with self.assertRaises(ValueError):
            render(good, bad)
        later = snapshot(good["observations"], 2)
        with self.assertRaises(ValueError):
            render(later, good)

    def test_complete_observation_with_error_is_invalid(self):
        target = "release:owner/repo"
        baseline = snapshot({target: observation(True, {})}, 1)
        current = snapshot({target: observation(True, {}, error="TimeoutError")}, 2)
        with self.assertRaises(ValueError):
            render(baseline, current)
