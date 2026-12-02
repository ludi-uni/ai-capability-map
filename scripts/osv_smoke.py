"""Opt-in OSV integration controls; no packages are installed or executed."""
import json
import sys
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock
from osv_lookup import is_active, query, target

def run():
    results = {}
    # Historical positive control from the GitHub advisory for urllib3.
    positive = query("PyPI", "urllib3", "1.26.17")
    expected = "GHSA-g4mx-q9vg-27p4"
    expected_ids = {expected, "CVE-2023-45803"}
    checked_at = datetime.fromisoformat(positive["checked_at"])
    found = any(
        is_active(record, checked_at)
        and expected_ids.intersection([record["id"], *record.get("aliases", [])])
        for group in positive["records"]
        for record in group["records"]
    )
    results["positive"] = {
        "pass": positive["complete"] and positive["status"] == "matches_found" and found,
        "expected_advisory": expected,
        "reference": f"https://github.com/advisories/{expected}",
        "response": positive}
    # A deliberately synthetic target exercises the empty-response path;
    # its nonexistence is not assumed proven by OSV.
    negative = query("PyPI", "acm-synthetic-control-7d9b12d60c", "0.0.0")
    results["empty_unverified_target"] = {
        "pass": negative["complete"] and negative["status"] == "no_matches_reported_unverified_target"
                and negative["artifact_identity_verified"] is False and not negative["records"],
        "response": negative}
    try:
        target("PyPI", "urllib3", "latest")
        rejected = False
    except ValueError:
        rejected = True
    results["invalid_version_syntax"] = {"pass": rejected}
    opener = Mock()
    opener.open.side_effect = TimeoutError("synthetic timeout")
    failure = query("PyPI", "urllib3", "1.26.17", opener)
    results["injected_timeout"] = {
        "pass": not failure["complete"] and failure["status"] == "unknown",
        "response": failure}
    return results

if __name__ == "__main__":
    results = run()
    # Use explicit booleans rather than asserting, which Python -O can disable.
    passed = all(v["pass"] for v in results.values())
    Path("osv-smoke-results.json").write_text(json.dumps(
        {"passed": passed, "controls": results}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, result in results.items():
        print(f"{name}: {'PASS' if result['pass'] else 'FAIL'}")
    sys.exit(0 if passed else 1)
