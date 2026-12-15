"""Read-only pilot. Run from a trusted clean base; never check out the PR."""
import argparse
from datetime import datetime, timedelta, timezone
import re
import subprocess
import sys

if __package__:
    from .weekly_research import ROOT, load_targets, strict_json
    from .weekly_review_plan import BASELINE_PATH, make_plan
else:
    from weekly_research import ROOT, load_targets, strict_json
    from weekly_review_plan import BASELINE_PATH, make_plan


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", *args], cwd=ROOT)


def observe():
    # No input file supplied by the PR; failed or partial collection is a hold.
    return strict_json(subprocess.check_output([
        sys.executable, "-B", "scripts/weekly_research.py", "--baseline", BASELINE_PATH
    ], cwd=ROOT, timeout=180))


def check(base, head):
    if not all(re.fullmatch("[0-9a-f]{40}", sha) for sha in (base, head)):
        raise ValueError("full commit IDs required")
    if git("rev-parse", "HEAD").decode().strip() != base or git("status", "--porcelain"):
        raise ValueError("expected clean trusted base")
    if git("rev-list", "-1", "--parents", head).decode().split() != [head, base]:
        raise ValueError("require one commit directly on current base")
    diff = git("diff-tree", "--no-commit-id", "--no-renames", "--no-abbrev", "-r", "-z", base, head)
    if not re.fullmatch(rb":100644 100644 [a-f0-9]{40} [a-f0-9]{40} M\0"
                        + re.escape(BASELINE_PATH.encode()) + rb"\0", diff):
        raise ValueError("require only the regular baseline file")
    if int(git("cat-file", "-s", f"{head}:{BASELINE_PATH}")) > 2_000_000:
        raise ValueError("oversized baseline")
    before = strict_json(git("show", f"{base}:{BASELINE_PATH}"))
    raw = git("show", f"{head}:{BASELINE_PATH}")
    candidate = strict_json(raw)
    plan = make_plan(before, candidate)
    if plan["status"] != "ready" or raw != plan["content"].encode():
        raise ValueError("not a canonical ready update")
    _, repos, packages = load_targets(ROOT)
    expected = {f"{kind}:{repo}" for repo in repos for kind in ("release", "repository_advisories")}
    expected.update(f"{kind}:{p['ecosystem']}:{p['name']}:{p['version']}"
                    for p in packages for kind in ("registry", "osv", "github_reviewed"))
    old, new = before["observations"], candidate["observations"]
    if old.keys() != expected or new.keys() != expected:
        raise ValueError("target coverage mismatch")
    if any(old[k] != new[k] and not k.startswith("release:") for k in expected):
        raise ValueError("non-release changes require manual review")
    stamp = datetime.fromisoformat(candidate["checked_at"])
    if not datetime.fromisoformat(before["checked_at"]) < stamp <= datetime.now(timezone.utc):
        raise ValueError("timestamp must advance, not into the future")
    fresh = observe()
    now = datetime.now(timezone.utc)
    if not now - timedelta(hours=24) <= stamp <= datetime.fromisoformat(fresh["checked_at"]) <= now:
        raise ValueError("expired or out-of-order observation")
    if fresh["unavailable"] or fresh["baseline_used"] is not True:
        raise ValueError("incomplete collection")
    verified = make_plan(before, {**fresh, "checked_at": candidate["checked_at"]})
    if verified["status"] != "ready" or verified["content"].encode() != raw:
        raise ValueError("independent observation mismatch")
    return verified["branch"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("head")
    args = parser.parse_args()
    try:
        branch = check(args.base, args.head)
    except (ValueError, TypeError, AttributeError, KeyError, OSError, RecursionError,
            subprocess.SubprocessError) as exc:
        print("HOLD:", exc, file=sys.stderr)
        return 1
    print("DATA_MATCH", args.base, args.head, branch)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
