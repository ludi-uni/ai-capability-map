"""Generate a review draft from two weekly research snapshots."""
import argparse
from datetime import datetime
import json
import sys
from pathlib import Path
from urllib.parse import urlencode

try:
    from .github_advisories import URL as GITHUB_ADVISORIES
    from .github_metadata import REPO
    from .package_identity import canonical_pypi, release_url
    from .weekly_research import (compare, read_json, validate_baseline,
                                  validate_observation, validate_snapshot_version)
except ImportError:
    from github_advisories import URL as GITHUB_ADVISORIES
    from github_metadata import REPO
    from package_identity import canonical_pypi, release_url
    from weekly_research import (compare, read_json, validate_baseline,
                                 validate_observation, validate_snapshot_version)


def target_details(target):
    source, _, scope = target.partition(":")
    if source in {"release", "repository_advisories"}:
        if not REPO.fullmatch(scope) or scope.split("/")[1] in {".", ".."}:
            raise ValueError("invalid repository observation target")
        base = "https://github.com/" + scope
        if source == "release":
            return base + "/releases", "公開版と配布物の対応を確認する。"
        return base + "/security/advisories", "公開一覧の変更と対象範囲を確認する。"

    if source not in {"registry", "osv", "github_reviewed"}:
        raise ValueError("unknown observation source")
    ecosystem, name, version = scope.split(":")
    registry_url = release_url(ecosystem, name, version)
    if source == "registry":
        return registry_url, "固定版の配布物と公開状態を確認する。"
    if source == "osv":
        return "https://google.github.io/osv.dev/post-v1-query/", "OSV の記録と固定版への適用範囲を確認する。"

    query = urlencode({
        "ecosystem": {"PyPI": "pip", "npm": "npm"}[ecosystem],
        "affects": f"{canonical_pypi(name) if ecosystem == 'PyPI' else name}@{version}",
        "type": "reviewed",
    })
    return f"{GITHUB_ADVISORIES}?{query}", "GitHub reviewed の記録と固定版への適用範囲を確認する。"


def snapshot(data):
    validate_snapshot_version(data["schema_version"], "snapshot")
    stamp = datetime.fromisoformat(data["checked_at"])
    if stamp.utcoffset() is None:
        raise ValueError("snapshot timestamp must include a timezone")
    observations = data["observations"]
    if not isinstance(observations, dict) or not observations:
        raise ValueError("snapshot must contain observations")
    for target, item in observations.items():
        target_details(target)
        validate_observation(item)
    return stamp, observations


def field_changes(before, after):
    changes = {}
    for field in sorted(before.keys() | after.keys()):
        if field in before and field in after and before[field] == after[field]:
            continue
        changes[field] = {side: values[field] for side, values in (("before", before), ("after", after))
                          if field in values}
    return changes


def changed_values(before, after):
    changes = field_changes(before, after)
    if "advisories" in changes:
        changes["advisories"] = field_changes(before.get("advisories", {}), after.get("advisories", {}))
    return changes


def render(baseline, current):
    previous_stamp, previous = snapshot(baseline)
    current_stamp, observations = snapshot(current)
    validate_baseline(baseline)
    if current_stamp < previous_stamp:
        raise ValueError("current snapshot predates the baseline")
    changes, unavailable = compare(observations, previous)

    parts = [
        "# 週次調査の更新候補",
        "",
        f"観測日時 `{previous_stamp.isoformat()}` → `{current_stamp.isoformat()}`",
        "",
        f"更新候補 **{len(changes)}件**、未確認 **{len(unavailable)}件**。",
        "",
    ]
    if not changes:
        parts.extend(["完了した照会に更新候補はありません。", ""])

    for change in changes:
        target, status = change["target"], change["status"]
        url, review = target_details(target)
        parts.extend([f"## `{target}`", ""])
        if status == "no_longer_tracked":
            parts.extend(["今回の対象一覧から外れた。対象一覧の変更理由を確認する。", ""])
        else:
            parts.append("追加観測。" if status == "added" else "値の変更を観測。")
            parts.extend([review, ""])
            details = changed_values(change.get("before", {}), change["after"])
            parts.extend("    " + line for line in json.dumps(details, ensure_ascii=True, indent=2).splitlines())
            parts.append("")
        parts.extend([f"[確認先]({url})", ""])

    if unavailable:
        parts.extend(["## 未確認", "", "照会を再実行して結果を確認する。", ""])
        for target in unavailable:
            url, _ = target_details(target)
            parts.append(f"- `{target}` · [確認先]({url})")
        parts.append("")

    return "\n".join(parts), bool(unavailable)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("current", type=Path)
    args = parser.parse_args()
    try:
        draft, incomplete = render(read_json(args.baseline), read_json(args.current))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError) as exc:
        parser.error(str(exc))
    print(draft, end="")
    return int(incomplete)


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
