"""Report catalog coverage, not verified AI ability."""
import argparse
import json
from pathlib import Path
try:
    from .validate import validate, load_json
except ImportError:
    from validate import validate, load_json

def summarize(root):
    errors = validate(root)
    if errors:
        raise ValueError("\n".join(errors))
    def records(kind):
        return {r["id"]: r for p in sorted((root / "data" / kind).glob("*.json"))
                for r in [load_json(p)]}
    caps, enablers, assessments, evidence = (records(k) for k in
        ("capabilities", "enablers", "assessments", "evidence"))
    general = {k for k, v in caps.items() if v["level"] == 2 and v["status"] != "deprecated"}
    live = {k for k, v in enablers.items() if v["status"] != "deprecated"}
    candidate, documented, executed, verified = set(), set(), set(), set()
    for a in assessments.values():
        c, e = a["capability_id"], a["enabler_id"]
        if a["status"] == "deprecated" or c not in general or e not in live:
            continue
        levels = [int(evidence[k]["level"][1:]) for k in a["support_evidence_ids"]
                  if evidence[k]["status"] != "deprecated"]
        if not levels:
            continue
        candidate.add(c)
        if max(levels) >= 1:
            documented.add(c)
        if max(levels) >= 3:
            executed.add(c)
        if a["outcome"] == "pass" and any(
            evidence[k]["status"] != "deprecated" and int(evidence[k]["level"][1:]) >= 4
            for k in a["outcome_evidence_ids"]):
            verified.add(c)
    return {"enablers": len(live), "general_capabilities": len(general),
            "candidate": len(candidate), "documented_or_higher": len(documented),
            "execution_evidence": len(executed), "verified_pass": len(verified),
            "documented_percent": round(100 * len(documented) / len(general), 2) if general else None,
            "uncovered_documented": sorted(general - documented)}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    print(json.dumps(summarize(args.root), ensure_ascii=False, indent=2))
