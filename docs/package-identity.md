# Package identity — initial increment

Read-only PyPI and npm exact-version metadata queries. No package downloads, installation, execution, arbitrary URLs, credentials, redirects or canonical catalog writes. 20s timeout, 4 MiB response cap, fixed HTTPS endpoints. Conservative input grammar; unsupported spellings fail closed. PyPI normalized project names and literal returned versions must match; npm returned name/version must match. File hashes are registry-reported, not locally verified. A successful registry lookup is not proof that a package belongs to an Enabler. That relationship requires separate official publisher evidence and manual review. No automatic upgrade of OSV artifact_identity_verified. 404 is not_found_reported, other failures unknown. Yanked/deprecated metadata is retained where available.

Usage: python scripts/package_identity.py PyPI urllib3 1.26.17
Usage: python scripts/package_identity.py npm playwright 1.51.1

Examples are historical metadata query targets, not installation recommendations. No live registry test yet; 12 synthetic tests. Package mapping registry, independent review and OSV integration remain pending.

Sources: https://docs.pypi.org/api/json/ ; https://github.com/npm/registry/blob/main/docs/REGISTRY-API.md ; https://github.com/npm/registry/blob/main/docs/responses/package-metadata.md

## Integration controls and regression fix

Validate catalog Run #24 (46765454338) ran 65 tests and reported eight errors in the test helper: Mock has no __enter__ magic method. Replace the helper's Mock with MagicMock; do not relax implementation checks or assertions. OSV smoke Run #2 (46765454266) succeeded on the same previous head.

Separate registry smoke workflow: three historical positive controls (PyPI urllib3 1.26.17, npm playwright 1.51.1, npm @playwright/test 1.51.1), two synthetic-name 404 controls, invalid-version local check and injected timeout. Positive controls must leave artifact and Enabler identity unverified. Synthetic names are not asserted to be globally nonexistent; if the registry returns something other than 404 the control fails and requires review. No package installation/download, credentials, catalog writes or release trigger. The output artifact is retained for 14 days. Same-repository PR or manual dispatch only. Keep this separate from ordinary offline validation. Actual branch protection settings remain unverified.

Corrected CI and live registry results pending. No new ecosystems, package mapping registry or OSV integration added. Independent review remains pending.

## Initial documented mapping and joined lookup

Previous head d24dd4102dd87a9a2383ab0fc4c0d78a1ef8630a: Validate catalog #26 65/65 PASS; OSV smoke #3 4/4 PASS; package identity smoke #1 7/7 PASS. Logs inspected, artifact upload confirmed (15549626537 and 15550271214); raw artifact contents not separately inspected.

Four documented mapping candidates across three Enablers, from official documentation (2026-12-02), not verified publisher provenance. Qdrant client results must never be attributed to its server. Offline registry validation is in CI. Opt-in joined lookup: `python scripts/package_audit.py --target enabler.microsoft.playwright PyPI playwright 1.51.0`. Explicit version required. If the registry fails or returns a mismatch, advisory lookup is skipped. Success confirms release metadata only. See [Advisory lookup](advisory-lookup.md#query-both-providers) for the optional GitHub reviewed scope.

At PR #3 head `530258c`, [package identity smoke #5](https://github.com/ludi-uni/ai-capability-map/actions/runs/46789571687) passed all seven controls, and [joined advisory smoke #3](https://github.com/ludi-uni/ai-capability-map/actions/runs/46789571776) passed the PyPI registry-to-OSV control.

See [publisher evidence](package-publisher-evidence.md) for the manual upstream and registry cross-check of all four candidates. The independent OSV implementation review remains pending.
