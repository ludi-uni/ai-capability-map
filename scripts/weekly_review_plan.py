"""Prepare a deterministic draft PR plan from weekly research snapshots."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

try:
    from .weekly_research import SCHEMA_VERSION, compare, read_json
    from .weekly_update_candidates import render
except ImportError:
    from weekly_research import SCHEMA_VERSION, compare, read_json
    from weekly_update_candidates import render


BASELINE_PATH = "research/weekly-baseline.json"


def make_plan(baseline, current):
    review, _ = render(baseline, current)
    observations = current["observations"]
    changes, unavailable = compare(observations, baseline["observations"])
    plan = {"change_count": len(changes), "unavailable": unavailable}
    if unavailable:
        return {**plan, "status": "incomplete"}
    if not changes:
        return {**plan, "status": "unchanged"}

    # Match equivalent retries even when the capture timestamps differ.
    fingerprint = json.dumps([baseline["observations"], observations],
                             sort_keys=True, separators=(",", ":"))
    identifier = hashlib.sha256(fingerprint.encode("utf-8")).hexdigest()[:24]
    proposed = {
        "schema_version": SCHEMA_VERSION,
        "checked_at": current["checked_at"],
        "observations": observations,
    }
    if len(review.encode("utf-8")) > 60_000:
        review = f"観測値の変更は {len(changes)} 件。全件の変更前後を Files changed で確認できる。\n"
    return {
        **plan,
        "status": "ready",
        "branch": f"weekly-review/{identifier}",
        "title": "Weekly research update",
        "body": review + "\n確認後にマージすると、次回の比較基準が更新される。\n",
        "path": BASELINE_PATH,
        "content": json.dumps(proposed, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("current", type=Path)
    args = parser.parse_args()
    try:
        plan = make_plan(read_json(args.baseline), read_json(args.current))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps(plan, ensure_ascii=False, indent=2))
    return int(plan["status"] == "incomplete")


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
