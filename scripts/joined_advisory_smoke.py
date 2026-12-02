"""Public API controls; no target code is downloaded or executed."""
import json
import sys
from pathlib import Path
from package_audit import assess, validate
from github_advisories import query

root = Path(__file__).resolve().parents[1]
rows = json.loads((root/"research/package-candidates.json").read_text())
ids = {json.loads(f.read_text())["id"] for f in (root/"data/enablers").glob("*.json")}
validate(rows,ids)
results = {}
targets = [
    ("enabler.microsoft.playwright", "PyPI", "playwright", "1.51.0"),
    ("enabler.qdrant.qdrant", "npm", "@qdrant/js-client-rest", "1.20.0"),
]
for enabler, ecosystem, name, version in targets:
    result = assess(rows, enabler, ecosystem, name, version, github=query)
    results[f"joined_{ecosystem}"] = {
        "pass": (
            result["status"] == "provider_lookup_complete"
            and result["osv"]["complete"] is True
            and result["github_advisories"]["complete"] is True
            and result["artifact_identity_verified"] is False
            and result["enabler_identity_verified"] is False
        ),
        "response": result,
    }
# GHSA-v845-jxx5-vc9f is fixed in 1.26.17; test an affected release.
positive = query("PyPI","urllib3","1.26.16")
results["github_positive"] = {"pass":positive["complete"] and positive["status"]=="matches_found" and any(r["ghsa_id"]=="GHSA-v845-jxx5-vc9f" for r in positive["records"]),"response":positive}
negative = query("npm","acm-synthetic-control-7d9b12d60c","0.0.0")
results["github_empty"] = {"pass":negative["complete"] and negative["status"]=="no_matches_reported_unverified_target","response":negative}
passed = all(x["pass"] for x in results.values())
Path("joined-advisory-smoke-results.json").write_text(json.dumps({"passed":passed,"controls":results},indent=2)+"\n")
for k,v in results.items():
    print(f"{k}: {'PASS' if v['pass'] else 'FAIL'}")
sys.exit(int(not passed))
