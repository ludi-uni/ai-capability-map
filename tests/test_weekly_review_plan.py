import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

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
    def test_redirected_candidate_and_plan_preserve_japanese(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = [Path(tmp) / name for name in ("before.json", "after.json")]
            for hour, path in enumerate(paths, 1):
                path.write_text(json.dumps(snapshot(f"版{hour}", hour)), encoding="utf-8")
            for script in ("weekly_update_candidates.py", "weekly_review_plan.py"):
                with self.subTest(script=script):
                    output = subprocess.check_output(
                        [sys.executable, str(ROOT / "scripts" / script), *paths],
                        env={**os.environ, "PYTHONIOENCODING": "cp932"}).decode("utf-8")
                    if script == "weekly_review_plan.py":
                        plan = json.loads(output)
                        self.assertEqual(json.loads(plan["content"]), snapshot("版2", 2))
                        output = plan["body"]
                    self.assertIn("週次調査の更新候補", output)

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

    def test_invalid_baseline_or_current_never_produces_plan(self):
        baseline = snapshot("v1", 1)
        current = snapshot("v2", 2)
        invalid = (
            ({**baseline, "schema_version": True}, current),
            (baseline, {**current, "schema_version": True}),
            ({**baseline, "observations": {TARGET: observation(True, {"tag_name": "v1"}, error="TimeoutError")}}, current),
            (baseline, {**current, "observations": {TARGET: observation(True, {"tag_name": "v2"}, error="TimeoutError")}}),
        )
        for before, after in invalid:
            with self.subTest(before=before, after=after):
                with self.assertRaises(ValueError):
                    make_plan(before, after)
