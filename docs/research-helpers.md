# Research helpers — initial increment

- `python scripts/catalog_coverage.py`: validate and summarize non-deprecated catalog records. Counts direct general-capability mappings with support evidence, separates E0 candidates, E1+ documentation, execution evidence, and E4+ PASS outcome evidence. Does not infer parent coverage or effective AI ability. CI prints coverage.
- `python scripts/github_metadata.py owner/repo ...`: opt-in read-only public GitHub metadata lookup, max 20 repositories per run, 15 second request timeout, no token, no redirects, no clone or execution. Output JSON to stdout. API errors return unknown/error and nonzero exit. Raw detected license is not a legal conclusion. No writes to canonical data.
- Four helper unit tests use synthetic/mock HTTP responses and the existing catalog. Network collection is not performed by CI.

Next increment: explicit repository identity mapping, duplicate detection and advisory lookup; no scheduler or automatic PR publication yet. Preserve human review and isolate any future execution.

## Repository identity increment

Eight public GitHub repository numeric IDs and canonical names checked via REST API; three remaining enablers have no explicit mapping. Registry is research metadata, not a schema change. `python scripts/repository_identity.py` validates references and reports unmapped IDs; `--repository owner/repo --repository-id NUMBER` checks candidates. Name-only matches are unconfirmed; ID matches after rename/transfer require review; conflicting names/IDs are flagged. Unmatched is not proof of uniqueness. Shared repositories, monorepos, mirrors and aliases need manual review, not automatic merging. No catalog writes or network requests by identity checker. CI validates the registry offline. Advisory lookup remains next.

## Advisory lookup increment

See [Advisory lookup](advisory-lookup.md). OSV-only initial read-only client, explicit package/version required; GitHub advisory provider and verified package mappings are pending. No live API test or audit completion claimed.
