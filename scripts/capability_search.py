"""Read-only capability search over the local catalog (standard library only)."""
import json
import unicodedata
from collections import defaultdict
from pathlib import Path
from web_search_terms import aliases_for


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


OUTCOMES = ("pass", "fail", "partial", "not_tested")
ENABLER_TYPES = ("executor", "connector", "knowledge", "procedure",
                 "observer", "verifier", "runtime", "controller")
LEVELS = tuple(f"E{i}" for i in range(6))


def matches_filters(match, min_support, outcome, enabler_type):
    assessment = match["assessment"]
    if outcome is not None and assessment["outcome"] != outcome:
        return False
    if enabler_type is not None and enabler_type not in match["enabler"].get("types", []):
        return False
    if min_support is not None:
        support_ids = set(assessment["support_evidence_ids"])
        if not any(e["id"] in support_ids and e["level"] in LEVELS
                   and LEVELS.index(e["level"]) >= LEVELS.index(min_support)
                   for e in match["evidence"]):
            return False
    return True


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

    def search(self, query, *, min_support=None, outcome=None, enabler_type=None):
        for value, choices in ((min_support, LEVELS), (outcome, OUTCOMES),
                               (enabler_type, ENABLER_TYPES)):
            if value is not None and value not in choices:
                raise ValueError(f"Invalid filter: {value}")
        filtered = any(v is not None for v in (min_support, outcome, enabler_type))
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
            def contains_all(values):
                return all(any(term in field for field in values) for term in terms)

            direct = contains_all(fields)
            own = contains_all(fields + [normalize(a) for a in aliases_for(capability)])
            support = [m for m in self.assessments.get(key, [])
                       if matches_filters(m, min_support, outcome, enabler_type)]
            if filtered and not support:
                continue
            found = []
            for match in support:
                enabler = match["enabler"]
                tool_fields = [enabler["id"], *enabler["name"].values(),
                               enabler.get("description", "")]
                if contains_all([normalize(v) for v in tool_fields]):
                    found.append(match)
            if not own and not found:
                continue
            rank = (0 if query == identifier else
                    1 if query in names else
                    2 if direct else 3 if own else 4)
            if not own:
                support = found
            matches.append((rank, key, {
                "capability": capability,
                "matches": support,
            }))
        return [item for _, _, item in sorted(matches, key=lambda x: x[:2])]
