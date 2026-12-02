"""Bounded, read-only OSV lookup for an explicitly identified package version."""
import argparse
import json
import re
import http.client
from datetime import datetime, timezone
from urllib.request import Request, build_opener, HTTPRedirectHandler

URL = "https://api.osv.dev/v1/query"
MAX_PAGES = 10
MAX_RECORDS = 3000
MAX_ALIASES = 128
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

def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("duplicate JSON key")
            result[key] = value
        return result
    def reject_constant(value):
        raise ValueError("invalid JSON constant")
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=reject_constant)

def read_complete_response(response, max_bytes):
    if response.getcode() != 200:
        raise ValueError("unexpected HTTP status")
    lengths = response.headers.get_all("Content-Length", [])
    if lengths and (len(lengths) != 1 or not re.fullmatch(r"[0-9]+", lengths[0])):
        raise ValueError("invalid response length")
    declared_length = int(lengths[0]) if lengths else None
    if declared_length is not None and declared_length > max_bytes:
        raise ValueError("response too large")
    raw = response.read(max_bytes + 1)
    if len(raw) > max_bytes:
        raise ValueError("response too large")
    if declared_length is not None and len(raw) != declared_length:
        raise ValueError("incomplete response body")
    return raw

def package_key(package):
    ecosystem, name = package.get("ecosystem"), package.get("name")
    if not isinstance(ecosystem, str) or not isinstance(name, str) or not name:
        raise ValueError("invalid package identity")
    if ecosystem == "PyPI":
        name = re.sub(r"[-_.]+", "-", name).lower()
    elif ecosystem == "NuGet":
        name = name.lower()
    elif ecosystem == "crates.io":
        name = name.lower().replace("_", "-")
    return ecosystem, name

def parse_page(data, expected_package):
    if not isinstance(data, dict) or set(data) - {"vulns", "next_page_token"}:
        raise ValueError("unexpected OSV response")
    records = data.get("vulns", [])
    token = data.get("next_page_token")
    if not isinstance(records, list) or (
        "next_page_token" in data and (not isinstance(token, str) or not token or len(token) > 8192)
    ):
        raise ValueError("invalid OSV page")
    if len(records) > MAX_RECORDS:
        raise ValueError("record limit reached")
    expected_key = package_key(expected_package)
    for v in records:
        if not isinstance(v, dict) or not isinstance(v.get("id"), str) or not v["id"]:
            raise ValueError("invalid vulnerability record")
        if not isinstance(v.get("aliases", []), list) or any(not isinstance(a, str) or not a for a in v.get("aliases", [])):
            raise ValueError("invalid aliases")
        if len(v.get("aliases", [])) > MAX_ALIASES:
            raise ValueError("alias limit reached")
        if "withdrawn" in v:
            stamp = v["withdrawn"]
            if not isinstance(stamp, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z", stamp):
                raise ValueError("invalid withdrawn timestamp")
            datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        if not isinstance(v.get("affected"), list) or not v["affected"]:
            raise ValueError("missing affected package information")
        matched = False
        for affected in v["affected"]:
            if not isinstance(affected, dict):
                raise ValueError("invalid affected package")
            ranges = affected.get("ranges", [])
            if not isinstance(ranges, list):
                raise ValueError("invalid affected ranges")
            for item in ranges:
                if not isinstance(item, dict) or not isinstance(item.get("events"), list) or any(not isinstance(e, dict) for e in item["events"]):
                    raise ValueError("invalid range events")
            if "package" not in affected and ranges and all(item.get("type") == "GIT" for item in ranges):
                continue
            if not isinstance(affected.get("package"), dict):
                raise ValueError("invalid affected package")
            matched |= package_key(affected["package"]) == expected_key
        if not matched:
            raise ValueError("response package identity mismatch")
    return records, token

def alias_groups(records):
    # Link record indices that share an identifier, including transitive aliases.
    parents = list(range(len(records)))
    sizes = [1] * len(records)
    owners = {}

    def root(index):
        while parents[index] != index:
            parents[index] = parents[parents[index]]
            index = parents[index]
        return index

    for index, record in enumerate(records):
        for identifier in (record["id"], *record.get("aliases", [])):
            left = root(index)
            right = root(owners.setdefault(identifier, index))
            if left != right:
                if sizes[left] < sizes[right]:
                    left, right = right, left
                parents[right] = left
                sizes[left] += sizes[right]

    groups = {}
    for index, record in enumerate(records):
        group = groups.setdefault(root(index), {"keys": set(), "records": []})
        group["keys"].update((record["id"], *record.get("aliases", [])))
        group["records"].append(record)
    return [{"identifiers": sorted(g["keys"]), "records": g["records"]} for g in groups.values()]

def is_active(record, checked_at):
    withdrawn = record.get("withdrawn")
    return withdrawn is None or datetime.fromisoformat(withdrawn.replace("Z", "+00:00")) > checked_at

def query(ecosystem, name, version, opener=None):
    payload = target(ecosystem, name, version)
    opener = opener or build_opener(NoRedirect())
    checked_at = datetime.now(timezone.utc)
    result = {"source": URL, "target": payload, "checked_at": checked_at.isoformat(),
              "status": "unknown", "complete": False, "artifact_identity_verified": False, "records": [], "pages": 0,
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
                raw = read_complete_response(response, MAX_BYTES)
            page, token = parse_page(strict_json(raw), payload["package"])
            if len(records) + len(page) > MAX_RECORDS:
                raise ValueError("total record limit reached")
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
    except (OSError, ValueError, TypeError, KeyError, http.client.HTTPException, RecursionError) as exc:
        result["error"] = type(exc).__name__ + ": " + str(exc)[:200]
    # Keep withdrawn records and raw affected ranges, without inferring a universal fixed version.
    result["records"] = alias_groups(records)
    active = any(is_active(record, checked_at) for record in records)
    if result["complete"]:
        result["status"] = "matches_found" if active else ("withdrawn_only" if records else "no_matches_reported_unverified_target")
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
