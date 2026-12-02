"""Public GitHub reviewed advisory lookup, limited to PyPI/npm."""
import argparse
import json
import re
import http.client
from datetime import datetime, timezone
from urllib.parse import urlencode, urlsplit, parse_qs
from urllib.request import Request, build_opener
try:
    from .package_identity import release_url, canonical_pypi, NoRedirect
    from .osv_lookup import strict_json
except ImportError:
    from package_identity import release_url, canonical_pypi, NoRedirect
    from osv_lookup import strict_json

URL = "https://api.github.com/advisories"
MAX_PAGES = 10
MAX_BYTES = 8 * 1024 * 1024

def next_cursor(headers, params):
    # Never follow a provider-supplied URL directly.
    link = headers.get("Link")
    if not link:
        return None
    links = re.findall(r'<([^>]+)>\s*;\s*rel="([^"]+)"', link)
    if not links:
        raise ValueError("unrecognized pagination header")
    next_links = [url for url, rel in links if rel == "next"]
    if not next_links:
        if 'rel="next"' in link:
            raise ValueError("unrecognized next link")
        return None
    if len(next_links) != 1:
        raise ValueError("ambiguous pagination")
    u = urlsplit(next_links[0])
    if u.scheme != "https" or u.netloc != "api.github.com" or u.path != "/advisories" or u.fragment:
        raise ValueError("unexpected pagination endpoint")
    q = parse_qs(u.query, strict_parsing=True, keep_blank_values=True)
    if any(q.get(k) != [str(v)] for k,v in params.items()) or set(q) != set(params) | {"after"}:
        raise ValueError("pagination query mismatch")
    cursors = q["after"]
    if len(cursors) != 1 or not cursors[0] or len(cursors[0]) > 8192:
        raise ValueError("invalid pagination cursor")
    return cursors[0]

def check_record(record, eco, name):
    if not isinstance(record, dict) or not re.fullmatch(r"GHSA-[a-z0-9]{4}-[a-z0-9]{4}-[a-z0-9]{4}", record.get("ghsa_id") or ""):
        raise ValueError("invalid advisory ID")
    if record.get("type") != "reviewed":
        raise ValueError("unexpected advisory scope")
    if "withdrawn_at" not in record:
        raise ValueError("missing withdrawal metadata")
    stamp = record["withdrawn_at"]
    if stamp is not None:
        if not isinstance(stamp, str) or not stamp.endswith("Z"):
            raise ValueError("invalid withdrawal metadata")
        datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    items = record.get("vulnerabilities")
    if not isinstance(items, list):
        raise ValueError("invalid vulnerability list")
    matched = False
    for item in items:
        pkg = item["package"]
        if pkg["ecosystem"] != eco:
            continue
        actual = pkg["name"]
        if not isinstance(actual, str):
            raise ValueError("invalid package name")
        if (canonical_pypi(actual) == canonical_pypi(name) if eco == "pip" else actual == name):
            if not isinstance(item.get("vulnerable_version_range"), str) or not item["vulnerable_version_range"]:
                raise ValueError("missing range")
            matched = True
    if not matched:
        raise ValueError("advisory package mismatch")

def query(ecosystem, name, version, opener=None):
    release_url(ecosystem, name, version)
    eco = {"PyPI":"pip", "npm":"npm"}[ecosystem]
    name = canonical_pypi(name) if eco == "pip" else name
    params = {"ecosystem":eco,"affects":name+"@"+version,"type":"reviewed","per_page":100}
    result = {"source":URL, "target":{"ecosystem":ecosystem,"name":name,"version":version},
              "scope":"reviewed", "checked_at":datetime.now(timezone.utc).isoformat(),
              "complete":False,"status":"unknown","records":[],"pages":0,
              "artifact_identity_verified":False,
              "limitations":"Provider-side version filter; excludes unreviewed and malware advisories. No independent version matching or safety conclusion."}
    opener = opener or build_opener(NoRedirect())
    cursor = None
    seen = set()
    try:
        for _ in range(MAX_PAGES):
            args = dict(params)
            if cursor:
                args["after"] = cursor
            req = Request(URL+"?"+urlencode(args), headers={"Accept":"application/vnd.github+json","User-Agent":"AI-Capability-Map-research","X-GitHub-Api-Version":"2026-03-10"})
            with opener.open(req, timeout=20) as response:
                if response.getcode() != 200:
                    raise ValueError("unexpected HTTP status")
                raw = response.read(MAX_BYTES+1)
                headers = response.headers
            if len(raw) > MAX_BYTES:
                raise ValueError("response too large")
            page = strict_json(raw)
            if not isinstance(page,list) or len(page)>100:
                raise ValueError("invalid advisory page")
            for record in page:
                check_record(record,eco,name)
            result["records"].extend(page)
            result["pages"] += 1
            cursor = next_cursor(headers,params)
            if cursor is None:
                result["complete"] = True
                break
            if cursor in seen:
                raise ValueError("repeated cursor")
            seen.add(cursor)
        if not result["complete"]:
            raise ValueError("page limit reached")
    except (OSError,ValueError,TypeError,KeyError,AttributeError,http.client.HTTPException,RecursionError) as exc:
        result["error"] = type(exc).__name__
    if result["complete"]:
        result["status"] = "matches_found" if any(r["withdrawn_at"] is None for r in result["records"]) else ("withdrawn_only" if result["records"] else "no_matches_reported_unverified_target")
    elif result["records"]:
        result["status"] = "partial"
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument("ecosystem")
    p.add_argument("name")
    p.add_argument("version")
    a = p.parse_args()
    try:
        result = query(a.ecosystem,a.name,a.version)
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return int(not result["complete"])

if __name__ == "__main__":
    raise SystemExit(main())
