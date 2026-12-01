"""Read public registry release metadata; never download distributions."""
import argparse
import json
import re
import http.client
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, build_opener, HTTPRedirectHandler
try:
    from .osv_lookup import strict_json
except ImportError:
    from osv_lookup import strict_json

MAX_BYTES = 4 * 1024 * 1024

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def canonical_pypi(name):
    return re.sub(r"[-_.]+", "-", name).lower()

def release_url(ecosystem, name, version):
    if not isinstance(name, str) or not isinstance(version, str):
        raise ValueError("invalid name/version")
    if len(name) > 214 or len(version) > 128:
        raise ValueError("name/version too long")
    if ecosystem == "PyPI":
        if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?", name):
            raise ValueError("invalid PyPI name")
        # Conservative subset of release spellings; exact response required.
        if not re.fullmatch(r"[0-9][A-Za-z0-9.!+_-]*", version):
            raise ValueError("explicit PyPI version required")
        return "https://pypi.org/pypi/" + quote(canonical_pypi(name), safe="") + "/" + quote(version, safe="") + "/json"
    if ecosystem == "npm":
        if not re.fullmatch(r"(?:@[a-z0-9][a-z0-9._-]*/)?[a-z0-9][a-z0-9._-]*", name):
            raise ValueError("invalid npm name")
        if not re.fullmatch(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?", version):
            raise ValueError("explicit npm version required")
        return "https://registry.npmjs.org/" + quote(name, safe="") + "/" + quote(version, safe="")
    raise ValueError("unsupported registry")

def parse_release(ecosystem, name, version, data):
    if not isinstance(data, dict):
        raise ValueError("invalid response")
    if ecosystem == "PyPI":
        info = data["info"]
        if not isinstance(info, dict) or canonical_pypi(info["name"]) != canonical_pypi(name) or info["version"] != version:
            raise ValueError("release identity mismatch")
        urls = data["urls"]
        if not isinstance(urls, list) or not urls or len(urls) > 2000:
            raise ValueError("missing or excessive distribution metadata")
        files = []
        for f in urls:
            filename, digest, yanked = f["filename"], f["digests"]["sha256"], f["yanked"]
            if not isinstance(filename, str) or not filename or len(filename) > 512 or any(ord(c) < 32 for c in filename) or not isinstance(digest, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", digest) or type(yanked) is not bool:
                raise ValueError("invalid distribution metadata")
            files.append({"filename": filename, "sha256_reported": digest.lower(), "yanked": yanked})
        return {"registry_name": info["name"], "registry_version": info["version"], "distributions": files}
    if data["name"] != name or data["version"] != version:
        raise ValueError("release identity mismatch")
    dist = data["dist"]
    digest = dist.get("shasum")
    integrity = dist.get("integrity")
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-fA-F]{40}", digest):
        raise ValueError("invalid npm shasum")
    if integrity is not None and (not isinstance(integrity, str) or len(integrity) > 2048):
        raise ValueError("invalid integrity metadata")
    deprecated = data.get("deprecated")
    if deprecated is not None and not isinstance(deprecated, str):
        raise ValueError("invalid deprecation metadata")
    return {"registry_name": name, "registry_version": version, "distributions": [{"sha1_reported": digest.lower(), "integrity_reported": integrity}], "deprecated": bool(deprecated)}

def lookup(ecosystem, name, version, opener=None):
    url = release_url(ecosystem, name, version)
    result = {"ecosystem": ecosystem, "name": name, "version": version,
              "source": url, "checked_at": datetime.now(timezone.utc).isoformat(),
              "status": "unknown", "registry_release_confirmed": False,
              "artifact_identity_verified": False, "enabler_identity_verified": False,
              "limitations": "Registry metadata only; file bytes, publisher linkage and provenance not verified."}
    opener = opener or build_opener(NoRedirect())
    try:
        req = Request(url, headers={"Accept": "application/json", "User-Agent": "AI-Capability-Map-research"})
        with opener.open(req, timeout=20) as response:
            if response.getcode() != 200:
                raise ValueError("unexpected HTTP status")
            raw = response.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("response too large")
        result.update(parse_release(ecosystem, name, version, strict_json(raw)))
        result.update(status="registry_release_confirmed", registry_release_confirmed=True)
    except HTTPError as exc:
        result["http_status"] = exc.code
        if exc.code == 404:
            result["status"] = "not_found_reported"
    except (ValueError, TypeError, KeyError, AttributeError, OSError, http.client.HTTPException, RecursionError) as exc:
        result["error"] = type(exc).__name__
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument("ecosystem", choices=["PyPI", "npm"])
    p.add_argument("name")
    p.add_argument("version")
    a = p.parse_args()
    try:
        result = lookup(a.ecosystem, a.name, a.version)
    except ValueError as exc:
        p.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["registry_release_confirmed"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
