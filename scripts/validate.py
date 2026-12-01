"""Validate local catalog records; no network access or tool execution."""
import argparse
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

KINDS = {"capabilities": "capability", "domains": "domain", "enablers": "enabler",
         "knowledge": "knowledge", "assessments": "assessment", "evidence": "evidence",
         "sources": "source"}

def load_json(path):
    def pairs(items):
        result = {}
        for k, v in items:
            if k in result:
                raise ValueError(f"duplicate JSON key: {k}")
            result[k] = v
        return result
    def reject_constant(value):
        raise ValueError(f"non-JSON number: {value}")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs,
                      parse_constant=reject_constant)

def validate(root):
    errors, index = [], {}
    validators = {}
    for directory, kind in KINDS.items():
        path = root / "schemas" / (kind + ".schema.json")
        try:
            schema = load_json(path)
            Draft202012Validator.check_schema(schema)
            validators[directory] = Draft202012Validator(schema, format_checker=FormatChecker())
        except Exception as exc:
            errors.append(f"{path}: invalid schema: {exc}")
    if errors:
        return errors
    data = root / "data"
    if not data.is_dir():
        return ["missing data directory"]
    for path in sorted(data.rglob("*.json")):
        parts = path.relative_to(data).parts
        if len(parts) != 2 or parts[0] not in KINDS:
            errors.append(f"{path}: unexpected record path")
            continue
        directory = parts[0]
        try:
            record = load_json(path)
        except (ValueError, OSError) as exc:
            errors.append(f"{path}: {exc}")
            continue
        invalid = list(validators[directory].iter_errors(record))
        if invalid:
            errors.extend(f"{path}: {list(e.absolute_path)}: {e.message}" for e in invalid)
            continue
        key = record["id"]
        if path.stem != key:
            errors.append(f"{path}: filename must match record ID")
        if key in index:
            errors.append(f"{path}: duplicate ID {key}")
            continue
        index[key] = (directory, record)
    if errors:
        return errors
    if not any(kind == "capabilities" for kind, _ in index.values()):
        errors.append("capability catalog is empty")
    if not any(kind == "domains" for kind, _ in index.values()):
        errors.append("domain catalog is empty")
    def reference(owner, target, kind):
        entry = index.get(target)
        if entry is None or entry[0] != kind:
            errors.append(f"{owner}: invalid {kind} reference {target}")
            return None
        return entry[1]
    def refs(owner, targets, kind):
        for target in targets:
            reference(owner, target, kind)
    for key, (kind, rec) in index.items():
        if kind in ("capabilities", "domains"):
            parent = rec["parent_id"]
            expected = key.rsplit(".", 1)[0] if "." in key else None
            if parent != expected:
                errors.append(f"{key}: parent must match ID hierarchy")
            if parent is not None:
                reference(key, parent, kind)
            if kind == "capabilities":
                if rec["level"] != key.count(".") + 1:
                    errors.append(f"{key}: invalid level")
                for field in ("related_ids", "requires_ids"):
                    targets = rec.get(field, [])
                    refs(key, targets, kind)
                    if key in targets:
                        errors.append(f"{key}: self reference in {field}")
                refs(key, rec.get("knowledge_ids", []), "knowledge")
        refs(key, rec.get("domain_scope", {}).get("domain_ids", []), "domains")
        refs(key, rec.get("source_ids", []), "sources")
        if kind in ("assessments", "evidence"):
            reference(key, rec["enabler_id"], "enablers")
            reference(key, rec["capability_id"], "capabilities")
        if kind == "assessments":
            def check_evidence(ids, subject, minimum=0):
                for target in ids:
                    ev = reference(key, target, "evidence")
                    if ev is None:
                        continue
                    for field in ("enabler_id", "capability_id", "tool_version"):
                        if ev[field] != rec[field]:
                            errors.append(f"{key}: evidence {target} {field} mismatch")
                    if ev["subject"] != subject:
                        errors.append(f"{key}: evidence {target} subject mismatch")
                    if sorted(ev["conditions"]) != sorted(rec["conditions"]):
                        errors.append(f"{key}: evidence {target} conditions mismatch")
                    if int(ev["level"][1:]) < minimum:
                        errors.append(f"{key}: evidence {target} below E{minimum}")
                    if ev["checked_at"] > rec["checked_at"]:
                        errors.append(f"{key}: evidence {target} postdates assessment")
            check_evidence(rec["support_evidence_ids"], "capability-support", 0)
            for axis, rating in rec["ratings"].items():
                check_evidence(rating["evidence_ids"], axis,
                               1 if isinstance(rating["value"], int) else 0)
            for field, value in rec.get("operational", {}).items():
                check_evidence(value["evidence_ids"], field, 1)
            check_evidence(rec["outcome_evidence_ids"], "outcome",
                           4 if rec["outcome"] != "not_tested" else 0)
    # Required dependencies must form an acyclic graph; related links may cycle.
    state = {}
    def visit(key):
        if state.get(key) == 1:
            errors.append(f"{key}: cyclic required dependency")
            return
        if state.get(key) == 2:
            return
        state[key] = 1
        for target in index[key][1].get("requires_ids", []):
            if target in index and index[target][0] == "capabilities":
                visit(target)
        state[key] = 2
    for key, (kind, _) in index.items():
        if kind == "capabilities":
            visit(key)
    return errors

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    errors = validate(args.root)
    if errors:
        print("\n".join(errors))
        raise SystemExit(1)
    print("Catalog validation passed")
