# Public vulnerability lookup — increment 1

OSV API POST /v1/query is the first provider. It accepts ecosystem + package name + explicit version and performs version matching itself. See https://google.github.io/osv.dev/post-v1-query/ and https://google.github.io/osv.dev/quickstart/. GitHub global advisories are a future separate provider (https://docs.github.com/en/rest/security-advisories/global-advisories); its default scope excludes malware and unreviewed advisories. Do not conflate provider coverage.

Usage: `python scripts/osv_lookup.py PyPI example 1.0` (illustrative target). This is opt-in, read-only, fixed HTTPS endpoint, no redirect, no credentials, no downloads or execution, no writes to catalog. Only supported ecosystems, explicit version, bounded pages (10), response (8 MiB/page) and request timeout (30s). Results retain original advisory records, aliases, affected ranges and withdrawal fields. Alias groups are transitive; do not treat all records in a group as having identical affected ranges. A fixed event is provider-reported range metadata, not a recommendation or proof a given version is safe. No custom version-range evaluator.

Statuses: matches_found, no_matches_reported_unverified_target, withdrawn_only, partial, unknown. Incomplete, malformed or failed responses never become negative findings. Pagination tokens are followed including token-only pages. Preserve partial findings. No absence claim for unsupported/unknown package identities. The caller must verify the actual distributed component, ecosystem, exact version and source; repository ID alone is insufficient. No package mapping is inferred for the existing 11 enablers. No version-specific findings are asserted for them. OSV version matching is provider-side and may be fuzzy; do not claim exact artifact verification. No dependency scanning or malware detection.

Twelve synthetic unit tests; live API test and independent review remain pending. CI does not contact the advisory service. Keep raw output in research workflow, never automatically overwrite published assessment or mark safe. GitHub advisory provider and package identity registry are separate next increments. No scheduled job.

See [self-review](osv-review.md) for stricter parsing and resource limits. Empty results explicitly retain unverified target identity. No live test yet.

Separate opt-in/targeted PR network smoke: [controls and limitations](osv-smoke.md). Ordinary validation remains offline. Execution results pending.
