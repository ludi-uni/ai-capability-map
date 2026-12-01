"""Bounded, read-only OSV lookup for an explicitly identified package version."""
import argparse
import json
import re
from datetime import datetime, timezone
from urllib.request import Request, build_opener, HTTPRedirectHandler

URL = "https://api.osv.dev/v1/query"
MAX_PAGES = 10
MAX_BYTES = 8 * 1024 * 1024
ECOSYSTEMS = {"PyPI", "npm", "Go", "crates.io", "Maven", "NuGet", "RubyGems", "Packagist"}

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def target(ecosystem, name, version):
    if ecosystem not in ECOSYSTEMS:
        raise ValueError("unsupported ecosystem")
    for value in (name, version):
        if not isinstance(value, str) or not value or len(value) > 512 or value != value.strip() or any(c.isspace() or ord(c) < 32 for c in value):
            raise ValueError("invalid package name or version")
    if not re.fullmatch(r"[A-Za-z0-9@._:/+~-]+", name):
        raise ValueError("invalid package name")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+!~-]*", version) or version.casefold() in {"latest", "main", "master", "unknown", "head", "stable"}:
        raise ValueError("explicit package version required")
    return {"package": {"ecosystem": ecosystem, "name": name}, "version": version}

def parse_page(data):
    if not isinstance(data, dict) or set(data) - {"vulns", "next_page_token"}:
        raise ValueError("unexpected OSV response")
    records = data.get("vulns", [])
    token = data.get("next_page_token")
    if not isinstance(records, list) or (token is not None and (not isinstance(token, str) or not token or len(token) > 8192)):
        raise ValueError("invalid OSV page")
    for v in records:
        if not isinstance(v, dict) or not isinstance(v.get("id"), str) or not v["id"]:
            raise ValueError("invalid vulnerability record")
        if not isinstance(v.get("aliases", []), list) or any(not isinstance(a, str) or not a for a in v.get("aliases", [])):
            raise ValueError("invalid aliases")
        if not isinstance(v.get("affected"), list) or not v["affected"]:
            raise ValueError("missing affected package information")
        for affected in v["affected"]:
            if not isinstance(affected, dict) or not isinstance(affected.get("package"), dict):
                raise ValueError("invalid affected package")
            if not isinstance(affected.get("ranges", []), list):
                raise ValueError("invalid affected ranges")
            for item in affected.get("ranges", []):
                if not isinstance(item, dict) or not isinstance(item.get("events"), list) or any(not isinstance(e, dict) for e in item["events"]):
                    raise ValueError("invalid range events")
    return records, token

def alias_groups(records):
    # Transitive alias grouping; retain original IDs and all source records.
    groups = []
    for record in records:
        keys = {record["id"], *record.get("aliases", [])}
        hits = [g for g in groups if g["keys"] & keys]
        merged = {"keys": keys, "records": [record]}
        for g in hits:
            merged["keys"].update(g["keys"])
            merged["records"].extend(g["records"])
            groups.remove(g)
        groups.append(merged)
    return [{"identifiers": sorted(g["keys"]), "records": g["records"]} for g in groups]

def query(ecosystem, name, version, opener=None):
    payload = target(ecosystem, name, version)
    opener = opener or build_opener(NoRedirect())
    result = {"source": URL, "target": payload, "checked_at": datetime.now(timezone.utc).isoformat(),
              "status": "unknown", "complete": False, "records": [], "pages": 0,
              "limitations": "OSV-reported matches only; no dependency, malware or runtime audit. A zero result is not proof of safety."}
    seen = set()
    records = []
    token = None
    try:
        for _ in range(MAX_PAGES):
            body = dict(payload)
            if token:
                body["page_token"] = token
            req = Request(URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "AI-Capability-Map-research"}, method="POST")
            with opener.open(req, timeout=30) as response:
                raw = response.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                raise ValueError("response too large")
            page, token = parse_page(json.loads(raw))
            records.extend(page)
            result["pages"] += 1
            if token is None:
                result["complete"] = True
                break
            if token in seen:
                raise ValueError("repeated page token")
            seen.add(token)
        if not result["complete"]:
            raise ValueError("page limit reached")
    except (OSError, ValueError, TypeError, KeyError) as exc:
        result["error"] = type(exc).__name__ + ": " + str(exc)[:200]
    # Keep withdrawn records and raw affected ranges, without inferring a universal fixed version.
    result["records"] = alias_groups(records)
    active = any(not v.get("withdrawn") for v in records)
    if result["complete"]:
        result["status"] = "matches_found" if active else ("withdrawn_only" if records else "no_matches_reported")
    elif records:
        result["status"] = "partial"
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument("ecosystem")
    p.add_argument("name")
    p.add_argument("version")
    a = p.parse_args()
    try:
        result = query(a.ecosystem, a.name, a.version)
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["complete"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
