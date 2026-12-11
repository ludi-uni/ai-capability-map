"""Read-only capability search over the local catalog (standard library only)."""
import json
import unicodedata
from collections import defaultdict
from pathlib import Path


def normalize(value):
    return unicodedata.normalize("NFKC", value).casefold().strip()


def load_records(root, kind):
    directory = root / "data" / kind
    if not directory.is_dir():
        raise ValueError(f"Missing catalog directory: {directory}")
    records = {}
    for path in sorted(directory.glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        key = record["id"]
        if key in records or path.stem != key:
            raise ValueError(f"Invalid or duplicate record ID: {path}")
        records[key] = record
    return records


class Catalog:
    def __init__(self, root):
        self.capabilities = load_records(root, "capabilities")
        self.enablers = load_records(root, "enablers")
        self.evidence = load_records(root, "evidence")
        self.assessments = defaultdict(list)
        for assessment in load_records(root, "assessments").values():
            capability_id = assessment["capability_id"]
            if capability_id not in self.capabilities:
                raise ValueError(f"Unknown capability: {capability_id}")
            ids = set(assessment["support_evidence_ids"])
            ids.update(assessment["outcome_evidence_ids"])
            for field in ("ratings", "operational"):
                for value in assessment.get(field, {}).values():
                    ids.update(value["evidence_ids"])
            self.assessments[capability_id].append({
                "assessment": assessment,
                "enabler": self.enablers[assessment["enabler_id"]],
                "evidence": [self.evidence[key] for key in sorted(ids)],
            })

    def search(self, query):
        query = normalize(query)
        if not query:
            raise ValueError("Search query must not be empty")
        terms = query.split()
        matches = []
        for key, capability in self.capabilities.items():
            identifier = normalize(key)
            names = [normalize(name) for name in capability["name"].values()]
            description = normalize(capability.get("description", ""))
            fields = [identifier, *names, description]
            if not all(any(term in field for field in fields) for term in terms):
                continue
            rank = (0 if query == identifier else
                    1 if query in names else
                    2 if any(query in field for field in fields[:-1]) else 3)
            matches.append((rank, key, {
                "capability": capability,
                "matches": self.assessments.get(key, []),
            }))
        return [item for _, _, item in sorted(matches, key=lambda x: x[:2])]
