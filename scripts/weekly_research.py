"""Compare read-only release and advisory snapshots for the Tier 1 pilot."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import http.client
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, build_opener

try:
    from .github_advisories import next_cursor, query as query_github
    from .github_metadata import REPO
    from .osv_lookup import NoRedirect, read_complete_response, strict_json
    from .package_audit import assess, key, validate
    from .package_identity import release_url
except ImportError:
    from github_advisories import next_cursor, query as query_github
    from github_metadata import REPO
    from osv_lookup import NoRedirect, read_complete_response, strict_json
    from package_audit import assess, key, validate
    from package_identity import release_url

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_VERSION = 1
MAX_PAGES = 10
PAGE_SIZE = 100
MAX_BYTES = 8 * 1024 * 1024
LOOKUP_ERRORS = (OSError, ValueError, KeyError, TypeError, AttributeError,
                 http.client.HTTPException, RecursionError)


def observation(complete, value, *, error=None):
    result = {"complete": complete, "value": value}
    if error:
        result["error"] = error
    return result


def validate_snapshot_version(version, label):
    if type(version) is not int or version != SCHEMA_VERSION:
        raise ValueError(f"unsupported {label} version")


def validate_observation(item, *, require_complete=False):
    if not isinstance(item, dict) or type(item.get("complete")) is not bool:
        raise ValueError("invalid observation")
    if item["complete"]:
        if not isinstance(item.get("value"), dict) or item.get("error") is not None:
            raise ValueError("invalid observation")
    elif require_complete:
        raise ValueError("invalid observation")


def github_get(path, params, opener):
    url = "https://api.github.com" + path
    if params:
        url += "?" + urlencode(params)
    request = Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "AI-Capability-Map-research",
        "X-GitHub-Api-Version": "2026-03-10",
    })
    with opener.open(request, timeout=20) as response:
        return strict_json(read_complete_response(response, MAX_BYTES)), response.headers


def latest_release(path, opener):
    try:
        release, _ = github_get(path, {}, opener)
        fields = {name: release[name] for name in ("tag_name", "published_at")}
        if (release["draft"] is not False or release["prerelease"] is not False
            or any(not isinstance(value, str) or not value for value in fields.values())):
            raise ValueError("invalid stable release metadata")
        return observation(True, fields)
    except LOOKUP_ERRORS as exc:
        return observation(False, None, error=type(exc).__name__)


def advisory_index(records, id_field, update_field, withdrawal_field, *, allow_repeats=False):
    result = {}
    for record in records:
        identity = record[id_field]
        updated = record[update_field]
        withdrawn = record.get(withdrawal_field)
        if (not isinstance(identity, str) or not identity
            or not isinstance(updated, str) or not updated
            or (withdrawn is not None and not isinstance(withdrawn, str))):
            raise ValueError("invalid advisory summary")
        entry = {"updated": updated, "withdrawn": withdrawn}
        if identity in result and (not allow_repeats or result[identity] != entry):
            raise ValueError("repeated advisory ID")
        result[identity] = entry
    return result


def repository_advisories(path, opener):
    params = {"state": "published", "per_page": PAGE_SIZE}
    found = {}
    cursor = None
    seen = set()
    try:
        for _ in range(MAX_PAGES):
            args = {**params, "after": cursor} if cursor else params
            records, headers = github_get(path, args, opener)
            if not isinstance(records, list) or len(records) > PAGE_SIZE:
                raise ValueError("invalid repository advisory page")
            page = advisory_index(records, "ghsa_id", "updated_at", "withdrawn_at")
            if found.keys() & page.keys():
                raise ValueError("repeated advisory ID")
            found.update(page)
            cursor = next_cursor(headers, params, path=path)
            if cursor is None:
                return observation(True, found)
            if cursor in seen:
                raise ValueError("repeated repository advisory cursor")
            seen.add(cursor)
        raise ValueError("repository advisory page limit reached")
    except LOOKUP_ERRORS as exc:
        return observation(False, found, error=type(exc).__name__)


def observe_repository(repository):
    opener = build_opener(NoRedirect())
    path = "/repos/" + repository
    return {
        f"release:{repository}": latest_release(path + "/releases/latest", opener),
        f"repository_advisories:{repository}": repository_advisories(path + "/security-advisories", opener),
    }


def summarize_package_provider(report, provider):
    if report is None:
        return observation(False, None, error="registry_unconfirmed")
    try:
        records = report["records"]
        if provider == "osv":
            entries = (record for group in records for record in group["records"])
            index = advisory_index(entries, "id", "modified", "withdrawn", allow_repeats=True)
        else:
            index = advisory_index(records, "ghsa_id", "updated_at", "withdrawn_at")
        return observation(report["complete"], {"status": report["status"], "advisories": index},
                           error=report.get("error"))
    except (KeyError, ValueError, TypeError) as exc:
        return observation(False, None, error=type(exc).__name__)


def observe_package(rows, target):
    ecosystem, name, version = target["ecosystem"], target["name"], target["version"]
    result = assess(rows, target["enabler_id"], ecosystem, name, version, github=query_github)
    registry = result["registry"]
    distributions = registry.get("distributions", [])
    distribution_status = {}
    if "deprecated" in registry:
        distribution_status["deprecated"] = registry["deprecated"]
    distribution_status["distributions"] = sorted(distributions, key=lambda item: json.dumps(item, sort_keys=True))
    label = f"{ecosystem}:{name}:{version}"
    return {
        f"registry:{label}": observation(registry["registry_release_confirmed"],
                                         {"status": registry["status"], **distribution_status},
                                         error=registry.get("error")),
        f"osv:{label}": summarize_package_provider(result["osv"], "osv"),
        f"github_reviewed:{label}": summarize_package_provider(result["github_advisories"], "github_reviewed"),
    }


def read_json(path):
    return strict_json(path.read_bytes())


def load_targets(root):
    targets = read_json(root / "research/weekly-targets.json")
    rows = read_json(root / "research/package-candidates.json")
    ids = {read_json(path)["id"] for path in (root / "data/enablers").glob("*.json")}
    validate(rows, ids)
    repositories, packages = targets["repositories"], targets["packages"]
    if (not isinstance(repositories, list) or not 1 <= len(repositories) <= 20
        or any(not isinstance(repo, str) or not REPO.fullmatch(repo) or repo.split("/")[1] in {".", ".."}
               for repo in repositories)
        or len({repo.lower() for repo in repositories}) != len(repositories)):
        raise ValueError("expected distinct, explicit owner/repo targets")
    if not isinstance(packages, list) or not 1 <= len(packages) <= 20:
        raise ValueError("expected 1–20 explicitly versioned package targets")
    registered = {(r["enabler_id"], *key(r["ecosystem"], r["name"])) for r in rows}
    seen = set()
    for target in packages:
        eco, name, version = target["ecosystem"], target["name"], target["version"]
        # Validate every target before issuing any request.
        release_url(eco, name, version)
        package = (*key(eco, name), version)
        if (target["enabler_id"], *package[:2]) not in registered or package in seen:
            raise ValueError("unexpected or duplicate package target")
        seen.add(package)
    return rows, repositories, packages


def validate_baseline(data):
    validate_snapshot_version(data["schema_version"], "baseline")
    previous = data["observations"]
    if not isinstance(previous, dict) or not previous:
        raise ValueError("baseline must contain complete observations")
    try:
        for item in previous.values():
            validate_observation(item, require_complete=True)
    except ValueError as exc:
        raise ValueError("baseline must contain complete observations") from exc
    return previous


def compare(current, previous):
    unavailable = [name for name, item in sorted(current.items()) if item["complete"] is not True]
    changes = []
    if previous is not None:
        for name in sorted(current.keys() | previous.keys()):
            if name not in current:
                changes.append({"target": name, "status": "no_longer_tracked"})
            elif current[name]["complete"] is not True:
                continue
            elif name not in previous:
                changes.append({"target": name, "status": "added", "after": current[name]["value"]})
            elif current[name]["value"] != previous[name]["value"]:
                changes.append({"target": name, "status": "changed",
                                "before": previous[name]["value"], "after": current[name]["value"]})
    return changes, unavailable


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, help="Compare against a prior complete report")
    args = parser.parse_args()
    try:
        rows, repositories, packages = load_targets(ROOT)
        previous = validate_baseline(read_json(args.baseline)) if args.baseline else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.error(str(exc))

    checked_at = datetime.now(timezone.utc).isoformat()
    observations = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        tasks = [pool.submit(observe_repository, repo) for repo in repositories]
        tasks += [pool.submit(observe_package, rows, target) for target in packages]
        for task in tasks:
            observations.update(task.result())
    changes, unavailable = compare(observations, previous)
    print(json.dumps({
        "schema_version": SCHEMA_VERSION, "checked_at": checked_at,
        "baseline_used": previous is not None, "observations": observations,
        "changes": changes, "unavailable": unavailable,
    }, ensure_ascii=True, indent=2, sort_keys=True))
    return int(bool(unavailable))


if __name__ == "__main__":
    raise SystemExit(main())
