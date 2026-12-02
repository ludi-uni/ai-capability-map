import json
import unittest

from scripts.weekly_research import ROOT, observation, read_json
from scripts.weekly_review_plan import BASELINE_PATH, make_plan


TARGET = "release:owner/repo"


def snapshot(tag, hour, complete=True):
    return {
        "schema_version": 1,
        "checked_at": f"2026-12-02T{hour:02d}:00:00Z",
        "observations": {TARGET: observation(complete, {"tag_name": tag})},
    }


class WeeklyReviewPlanTests(unittest.TestCase):
    def test_checked_in_baseline_is_complete(self):
        baseline = read_json(ROOT / BASELINE_PATH)
        self.assertEqual(make_plan(baseline, baseline)["status"], "unchanged")

    def test_complete_change_creates_candidate_with_stable_retry_branch(self):
        baseline = snapshot("v1", 1)
        current = snapshot("v2", 2)
        plan = make_plan(baseline, current)
        self.assertEqual(plan["status"], "ready")
        self.assertEqual(plan["path"], BASELINE_PATH)
        self.assertEqual(json.loads(plan["content"]), current)
        self.assertIn("https://github.com/owner/repo/releases", plan["body"])
        self.assertEqual(plan["branch"], make_plan(baseline, snapshot("v2", 3))["branch"])
        self.assertNotEqual(plan["branch"], make_plan(baseline, snapshot("v3", 3))["branch"])

    def test_unchanged_and_incomplete_runs_never_offer_publication(self):
        baseline = snapshot("v1", 1)
        for current, status in ((snapshot("v1", 2), "unchanged"),
                                (snapshot("v2", 2, complete=False), "incomplete")):
            with self.subTest(status=status):
                plan = make_plan(baseline, current)
                self.assertEqual(plan["status"], status)
                self.assertNotIn("branch", plan)
                self.assertNotIn("content", plan)
