"""Search capabilities and their documented support."""
import argparse
import json
import sys
from pathlib import Path

from capability_search import Catalog, LEVELS, OUTCOMES, ENABLER_TYPES


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--min-support", choices=LEVELS,
                        help="Minimum level of at least one capability-support claim")
    parser.add_argument("--outcome", choices=OUTCOMES)
    parser.add_argument("--enabler-type", choices=ENABLER_TYPES)
    args = parser.parse_args(argv)
    try:
        results = Catalog(args.root).search(args.query, min_support=args.min_support,
                                            outcome=args.outcome, enabler_type=args.enabler_type)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"Catalog search error: {exc}\n")
    if args.format == "json":
        print(json.dumps({"format_version": "0.1.0", "results": results},
                         ensure_ascii=True, indent=2))
    else:
        for result in results:
            cap = result["capability"]
            print(f'{cap["id"]}: {cap["name"]["ja"]} [{cap["status"]}]')
            if not result["matches"]:
                print("  No recorded assessments")
            for match in result["matches"]:
                a = match["assessment"]
                levels = {e["id"]: e["level"] for e in match["evidence"]}
                support = ", ".join(levels[i] for i in a["support_evidence_ids"])
                roles = ", ".join(match["enabler"]["types"])
                print(f'  {match["enabler"]["id"]} | {a["id"]} | '
                      f'support: {support} | outcome: {a["outcome"]} | type: {roles}')
        if not results:
            print("No matching capabilities")
    return 0


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
