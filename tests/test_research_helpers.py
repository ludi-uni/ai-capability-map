import io
import http.client
import json
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from scripts.catalog_coverage import summarize
from scripts.github_metadata import fetch, main

ROOT = Path(__file__).resolve().parents[1]

class ResearchHelperTests(unittest.TestCase):
    def test_catalog_summary(self):
        result = summarize(ROOT)
        self.assertGreater(result["general_capabilities"], 0)
        self.assertLessEqual(result["documented_or_higher"], result["candidate"])
        self.assertEqual(len(result["uncovered_documented"]),
                         result["general_capabilities"] - result["documented_or_higher"])

    def test_metadata(self):
        opener = Mock()
        opener.open.return_value = io.BytesIO(json.dumps({
            "full_name": "example/tool", "archived": False,
            "license": {"spdx_id": "MIT"}
        }).encode())
        result = fetch("example/tool", opener)
        self.assertEqual(result["github_detected_spdx"], "MIT")
        self.assertFalse(result["archived"])
        self.assertIsNone(result["disabled"])
        self.assertEqual(opener.open.call_args.args[0].full_url,
                         "https://api.github.com/repos/example/tool")

    def test_invalid_repo(self):
        opener = Mock()
        for repo in ["https://example.com/a", "a/../b", "a/.."]:
            with self.assertRaises(ValueError):
                fetch(repo, opener)
        opener.open.assert_not_called()

    def test_identity_mismatch(self):
        opener = Mock()
        opener.open.return_value = io.BytesIO(b'{"full_name":"other/tool"}')
        with self.assertRaises(ValueError):
            fetch("example/tool", opener)

    def test_bad_response_does_not_discard_the_other_repositories(self):
        for bad in (b'[]', b'{"full_name":null}', b'{"full_name":"b/tool","license":"bad"}',
                    http.client.IncompleteRead(b"")):
            with self.subTest(bad=bad), patch("scripts.github_metadata.build_opener") as build, \
                    patch("sys.argv", ["github_metadata.py", "a/tool", "b/tool", "c/tool"]), \
                    patch("sys.stdout", new_callable=io.StringIO) as output:
                build.return_value.open.side_effect = [
                    io.BytesIO(b'{"full_name":"a/tool"}'),
                    io.BytesIO(bad) if isinstance(bad, bytes) else bad,
                    io.BytesIO(b'{"full_name":"c/tool"}'),
                ]
                self.assertEqual(main(), 1)
                results = json.loads(output.getvalue())
                self.assertEqual([row["repository"] for row in results], ["a/tool", "b/tool", "c/tool"])
                self.assertEqual(results[1]["status"], "unknown")
                self.assertNotIn("error", results[0])
                self.assertNotIn("error", results[2])
