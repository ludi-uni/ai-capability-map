# Research helpers — initial increment

- `python scripts/catalog_coverage.py`: validate and summarize non-deprecated catalog records. Counts direct general-capability mappings with support evidence, separates E0 candidates, E1+ documentation, execution evidence, and E4+ PASS outcome evidence. Does not infer parent coverage or effective AI ability. CI prints coverage.
- `python scripts/github_metadata.py owner/repo ...`: opt-in read-only public GitHub metadata lookup, max 20 repositories per run, 15 second request timeout, no token, no redirects, no clone or execution. Output JSON to stdout. API errors return unknown/error and nonzero exit. Raw detected license is not a legal conclusion. No writes to canonical data.
- Four helper unit tests use synthetic/mock HTTP responses and the existing catalog. Network collection is not performed by CI.

Next increment: explicit repository identity mapping, duplicate detection and advisory lookup; no scheduler or automatic PR publication yet. Preserve human review and isolate any future execution.
