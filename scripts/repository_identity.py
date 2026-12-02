"""Offline repository identity registry and candidate duplicate checks."""
import argparse
import json
import re
from pathlib import Path

def normalize(repo):
    if not isinstance(repo, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+", repo) or repo.split("/")[1] in (".", ".."):
        raise ValueError("expected owner/repo")
    return repo.casefold()

def validate_registry(rows, enabler_ids):
    if not isinstance(rows, list):
        raise ValueError("registry must be an array")
    names, ids, links = set(), set(), set()
    for row in rows:
        name = normalize(row["repository"])
        rid = row["repository_id"]
        eid = row["enabler_id"]
        if type(rid) is not int or rid <= 0 or eid not in enabler_ids:
            raise ValueError("invalid repository identity or enabler reference")
        if row["source_url"].casefold() != ("https://api.github.com/repos/" + name):
            raise ValueError("invalid identity source")
        if name in names or rid in ids or eid in links:
            raise ValueError("duplicate or ambiguous repository mapping; manual review required")
        names.add(name)
        ids.add(rid)
        links.add(eid)
    return rows

def match(rows, repository, repository_id=None):
    name = normalize(repository)
    if repository_id is not None and (type(repository_id) is not int or repository_id <= 0):
        raise ValueError("invalid numeric repository ID")
    by_name = next((r for r in rows if normalize(r["repository"]) == name), None)
    by_id = next((r for r in rows if r["repository_id"] == repository_id), None)
    if repository_id is not None and by_name and by_name["repository_id"] != repository_id:
        return {"status": "conflict", "matches": [r for r in (by_name, by_id) if r]}
    if by_id:
        return {"status": "existing" if by_name else "renamed_or_transferred", "matches": [by_id]}
    if by_name:
        return {"status": "name_match_unconfirmed", "matches": [by_name]}
    return {"status": "unmatched", "matches": []}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--repository")
    p.add_argument("--repository-id", type=int)
    a = p.parse_args()
    rows = json.loads((a.root / "research/repository-identities.json").read_text(encoding="utf-8"))
    ids = {json.loads(f.read_text(encoding="utf-8"))["id"] for f in (a.root / "data/enablers").glob("*.json")}
    validate_registry(rows, ids)
    result = match(rows, a.repository, a.repository_id) if a.repository else {"mapped": len(rows), "unmapped": sorted(ids - {r["enabler_id"] for r in rows})}
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
