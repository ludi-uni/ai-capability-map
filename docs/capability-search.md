# Capability search (Phase 3.1)

Run from the repository root:

```sh
python scripts/search.py C10
python scripts/search.py ブラウザ --format json
```

Search matches capability IDs, Japanese/English names and descriptions using normalized case-insensitive substring matching (all whitespace-separated terms must match). Exact IDs and names rank first; ties use IDs. Results include capabilities with no recorded assessments. JSON format version 0.1.0 includes original capability, assessment, enabler and referenced evidence records. Evidence levels are per claim, and outcomes are reported separately; neither implies suitability for the current environment. No network, tool installation or catalog writes occur. Run `python scripts/validate.py` separately for catalog validation. No matches is a successful empty result; invalid input or unreadable catalog returns nonzero. Text is a summary; JSON preserves detailed records. Semantic search and web/MCP interfaces are deferred.

## Phase 3.2: filters

```sh
python scripts/search.py C10 --min-support E1 --outcome not_tested --enabler-type executor --format json
```

Filters are ANDed on the same assessment/enabler pair. A minimum support level matches when at least one referenced capability-support claim meets the threshold; unrelated rating or outcome evidence does not count. Outcome is the recorded value, not a new verification. Type is an exact enabler type. When any filter is supplied, capabilities with no matching pairs are omitted; without filters the original behavior and JSON format remain unchanged. E0–E5 are evidence levels, not rankings or guarantees.
