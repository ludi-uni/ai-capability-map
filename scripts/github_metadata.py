"""Read public GitHub repository metadata only. No cloning or execution."""
import argparse
import http.client
import json
import re
from datetime import datetime, timezone
from urllib.request import Request, build_opener, HTTPRedirectHandler

REPO = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+")

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def fetch(repo, opener=None):
    if not REPO.fullmatch(repo) or repo.split("/")[1] in (".", ".."):
        raise ValueError("expected owner/repo")
    url = "https://api.github.com/repos/" + repo
    request = Request(url, headers={"Accept": "application/vnd.github+json",
                                    "User-Agent": "AI-Capability-Map-research"})
    opener = opener or build_opener(NoRedirect())
    with opener.open(request, timeout=15) as response:
        raw = response.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("response too large")
    data = json.loads(raw)
    if (not isinstance(data, dict) or not isinstance(data.get("full_name"), str)
            or data["full_name"].casefold() != repo.casefold()):
        raise ValueError("repository identity mismatch")
    if data.get("license") is not None and not isinstance(data["license"], dict):
        raise ValueError("invalid license metadata")
    license_data = data.get("license") or {}
    return {"repository": data["full_name"], "repository_id": data.get("id"), "source_url": url,
            "checked_at": datetime.now(timezone.utc).isoformat(),
            "archived": data.get("archived"), "disabled": data.get("disabled"),
            "pushed_at": data.get("pushed_at"), "default_branch": data.get("default_branch"),
            "github_detected_spdx": license_data.get("spdx_id"),
            "limitations": "GitHub metadata only; not a license or security audit"}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("repositories", nargs="+")
    args = parser.parse_args()
    if len(args.repositories) > 20:
        parser.error("maximum 20 repositories per run")
    results, failed = [], False
    for repo in dict.fromkeys(args.repositories):
        try:
            results.append(fetch(repo))
        except (OSError, ValueError, KeyError, TypeError, http.client.HTTPException, RecursionError) as exc:
            failed = True
            results.append({"repository": repo, "error": type(exc).__name__, "status": "unknown"})
    print(json.dumps(results, ensure_ascii=False, indent=2))
    return int(failed)

if __name__ == "__main__":
    raise SystemExit(main())
