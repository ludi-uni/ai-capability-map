# Capability search (Phase 3.1)

Run from the repository root:

```sh
python scripts/search.py C10
python scripts/search.py ブラウザ --format json
```

Search matches capability IDs, Japanese/English names and descriptions using normalized case-insensitive substring matching (all whitespace-separated terms must match). Exact IDs and names rank first; ties use IDs. Results include capabilities with no recorded assessments. JSON format version 0.1.0 includes original capability, assessment, enabler and referenced evidence records. Evidence levels are per claim, and outcomes are reported separately; neither implies suitability for the current environment. No network, tool installation or catalog writes occur. Run `python scripts/validate.py` separately for catalog validation. No matches is a successful empty result; invalid input or unreadable catalog returns nonzero. Text is a summary; JSON preserves detailed records. Semantic search, evidence filters and web/MCP interfaces are deferred.
