"""Join documented package candidates with registry and advisory lookups."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit
try:
    from .github_advisories import query as query_github
    from .package_identity import lookup, release_url, canonical_pypi
    from .osv_lookup import query
except ImportError:
    from github_advisories import query as query_github
    from package_identity import lookup, release_url, canonical_pypi
    from osv_lookup import query

def key(eco, name):
    return eco, canonical_pypi(name) if eco == "PyPI" else name

def validate(rows, ids):
    if not isinstance(rows, list):
        raise ValueError("expected array")
    seen = set()
    for row in rows:
        eco, name = row["ecosystem"], row["name"]
        release_url(eco, name, "1.0.0")
        k = key(eco, name)
        source = urlsplit(row["source_url"])
        if (row["enabler_id"] not in ids or row["role"] not in {"primary", "client"}
            or row["status"] != "documented_candidate" or source.scheme != "https"
            or not source.hostname or source.username or source.password or k in seen):
            raise ValueError("invalid or ambiguous package candidate")
        seen.add(k)
    return rows

def assess(rows, enabler, ecosystem, name, version, registry=lookup, osv=query, *, github=None):
    matches = [r for r in rows if r["enabler_id"] == enabler and key(r["ecosystem"], r["name"]) == key(ecosystem, name)]
    if len(matches) != 1:
        raise ValueError("explicit documented package candidate required")
    row = matches[0]
    release = registry(ecosystem, row["name"], version)
    result = {"mapping": row, "registry": release, "osv": None,
              "status": "registry_unconfirmed", "artifact_identity_verified": False,
              "enabler_identity_verified": False,
              "limitations": "Documented mapping candidate, not verified provenance. Client results never establish server security."}
    if github is not None:
        result["github_advisories"] = None
    if (release.get("registry_release_confirmed") is not True
        or release.get("ecosystem") != ecosystem
        or release.get("registry_version") != version
        or not isinstance(release.get("registry_name"), str)
        or key(ecosystem, release["registry_name"]) != key(ecosystem, row["name"])):
        return result
    target = (ecosystem, row["name"], version)
    result["osv"] = osv(*target)
    reports = [result["osv"]]
    if github is not None:
        result["github_advisories"] = github(*target)
        reports.append(result["github_advisories"])
    result["status"] = (
        "provider_lookup_complete" if all(report.get("complete") is True for report in reports)
        else "provider_lookup_incomplete"
    )
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--target", nargs=4, metavar=("ENABLER","ECOSYSTEM","NAME","VERSION"))
    p.add_argument("--github-advisories", action="store_true", help="Also look up GitHub reviewed advisories")
    a = p.parse_args()
    if a.github_advisories and not a.target:
        p.error("--github-advisories requires --target")
    rows = json.loads((a.root / "research/package-candidates.json").read_text(encoding="utf-8"))
    ids = {json.loads(f.read_text(encoding="utf-8"))["id"] for f in (a.root / "data/enablers").glob("*.json")}
    validate(rows, ids)
    result = (
        assess(rows, *a.target, github=query_github if a.github_advisories else None)
        if a.target else {"candidates": len(rows), "enablers": len({r["enabler_id"] for r in rows})}
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(bool(a.target) and result["status"] != "provider_lookup_complete")

if __name__ == "__main__":
    raise SystemExit(main())
