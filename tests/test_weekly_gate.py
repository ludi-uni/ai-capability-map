"""Exercise Git object boundaries without checking out proposed code or using the network."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts import weekly_gate as gate


class WeeklyGateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.path = self.dir / gate.BASELINE_PATH
        self.path.parent.mkdir()
        self.now = datetime.now(timezone.utc)
        self.old = json.loads((gate.ROOT / gate.BASELINE_PATH).read_bytes())
        self.old["checked_at"] = (self.now - timedelta(days=7)).isoformat()
        self.put(self.old)
        self.run_git("init", "-q")
        self.base = self.commit()
        self.update = deepcopy(self.old)
        self.update["checked_at"] = (self.now - timedelta(minutes=5)).isoformat()
        self.release = next(k for k in self.update["observations"] if k.startswith("release:"))
        self.update["observations"][self.release]["value"]["tag_name"] = "test-release"
        self.fresh = dict(deepcopy(self.update), checked_at=self.now.isoformat(),
                          baseline_used=True, unavailable=[])

    def put(self, obj):
        self.path.write_bytes((json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode())

    def run_git(self, *args):
        return subprocess.check_output(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                                        "-c", "core.autocrlf=false", *args], cwd=self.dir).decode().strip()

    def commit(self):
        self.run_git("add", ".")
        self.run_git("commit", "-qm", "fixture")
        return self.run_git("rev-parse", "HEAD")

    def check(self, expected=None, *, network_error=False):
        self.put(self.update)
        head = self.commit()
        self.run_git("checkout", "-q", "--detach", self.base)
        with patch.object(gate, "git", lambda *a: subprocess.check_output(["git", *a], cwd=self.dir)), \
             patch.object(gate, "observe", return_value=self.fresh,
                          side_effect=OSError if network_error else None):
            if network_error:
                self.assertRaises(OSError, gate.check, self.base, head)
            elif expected:
                self.assertRaisesRegex(ValueError, expected, gate.check, self.base, head)
            else:
                self.assertTrue(gate.check(self.base, head).startswith("weekly-review/"))

    def test_matching_release(self):
        self.check()

    def test_extra_file(self):
        (self.dir / "gate.py").write_text("raise AssertionError")
        self.check("regular baseline")

    def test_incomplete(self):
        self.update["observations"][self.release]["complete"] = False
        self.check("canonical")

    def test_missing_target(self):
        del self.update["observations"][self.release]
        self.check("coverage")

    def test_timestamp_only(self):
        self.update["observations"] = self.old["observations"]
        self.check("canonical")

    def test_stale(self):
        self.update["checked_at"] = (self.now - timedelta(days=2)).isoformat()
        self.check("expired")

    def test_advisory(self):
        key = next(k for k in self.update["observations"] if k.startswith("repository_advisories:"))
        self.update["observations"][key]["value"]["test"] = {}
        self.check("non-release")

    def test_unverified_claim(self):
        self.update["observations"][self.release]["value"]["tag_name"] = "not-observed"
        self.check("independent")

    def test_network_failure(self):
        self.check(network_error=True)
