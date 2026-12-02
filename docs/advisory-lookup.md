# Public vulnerability lookup — increment 1

OSV API POST /v1/query is the first provider. It accepts ecosystem + package name + explicit version and performs version matching itself. See https://google.github.io/osv.dev/post-v1-query/ and https://google.github.io/osv.dev/quickstart/. GitHub global advisories are a future separate provider (https://docs.github.com/en/rest/security-advisories/global-advisories); its default scope excludes malware and unreviewed advisories. Do not conflate provider coverage.

Usage: `python scripts/osv_lookup.py PyPI example 1.0` (illustrative target). This is an opt-in, read-only query to a fixed HTTPS endpoint with redirects disabled. Requests carry no origin authentication. Python uses the system proxy configuration, which can supply proxy authentication. The client requires a supported ecosystem and explicit version, and limits responses to 10 pages of 8 MiB each, 3,000 records in total and 128 aliases per record. The 30-second socket timeout does not impose a deadline on the whole lookup. Results retain original advisory records, aliases, affected ranges and withdrawal fields. Transitive alias grouping preserves provider order within each group. Version matching is performed by OSV.

Statuses: matches_found, no_matches_reported_unverified_target, withdrawn_only, partial, unknown. Incomplete, malformed or failed responses never become negative findings. Pagination tokens are followed including token-only pages. Preserve partial findings. No absence claim for unsupported/unknown package identities. The caller must verify the actual distributed component, ecosystem, exact version and source; repository ID alone is insufficient. No package mapping is inferred for the existing 11 enablers. No version-specific findings are asserted for them. OSV version matching is provider-side and may be fuzzy; do not claim exact artifact verification. No dependency scanning or malware detection.

Twelve synthetic unit tests; live API test and independent review remain pending. CI does not contact the advisory service. Keep raw output in research workflow, never automatically overwrite published assessment or mark safe. GitHub advisory provider and package identity registry are separate next increments. No scheduled job.

See [self-review](osv-review.md) for stricter parsing and resource limits. Empty results explicitly retain unverified target identity. No live test yet.

Separate opt-in/targeted PR network smoke: [controls and limitations](osv-smoke.md). Ordinary validation remains offline. Execution results pending.

## GitHub provider increment

Public GET /advisories with explicit reviewed scope, ecosystem pip/npm and affects=package@version. See https://docs.github.com/en/rest/security-advisories/global-advisories. No token, fixed HTTPS endpoint, no redirects, 10 pages maximum, 100 records per page, 8 MiB/page, 20s timeout. Reconstruct cursor URLs only after checking endpoint and query; strict pagination may reject legitimate provider link variations (unknown/partial). Preserve source records, ranges and withdrawal information; no independent version evaluator. Excludes malware and unreviewed advisories.

At PR #3 head `530258c`, [Validate catalog #33](https://github.com/ludi-uni/ai-capability-map/actions/runs/46789571683) passed 79 tests and catalog validation. [Joined advisory smoke #3](https://github.com/ludi-uni/ai-capability-map/actions/runs/46789571776) passed the Playwright PyPI registry-to-OSV check and the two standalone GitHub controls. The workflow uploaded [the results artifact](https://github.com/ludi-uni/ai-capability-map/actions/runs/46789571776/artifacts/15561415427).

## Query both providers

```sh
python scripts/package_audit.py --github-advisories --target enabler.microsoft.playwright PyPI playwright 1.51.0
```

The command checks exact release metadata first and then queries OSV and GitHub reviewed advisories. Omitting `--github-advisories` uses OSV alone. Without `--target`, the command validates the mapping file offline. The output keeps each provider's status and records. If either requested lookup is incomplete, the command exits nonzero and preserves both reports. Reports may contain overlapping advisories and should be read separately. Completion describes the requested lookups. Artifact identity, publisher linkage, dependencies and installation safety require separate evidence.
