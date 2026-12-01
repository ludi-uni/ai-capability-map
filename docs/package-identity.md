# Package identity — initial increment

Read-only PyPI and npm exact-version metadata queries. No package downloads, installation, execution, arbitrary URLs, credentials, redirects or canonical catalog writes. 20s timeout, 4 MiB response cap, fixed HTTPS endpoints. Conservative input grammar; unsupported spellings fail closed. PyPI normalized project names and literal returned versions must match; npm returned name/version must match. File hashes are registry-reported, not locally verified. A successful registry lookup is not proof that a package belongs to an Enabler. That relationship requires separate official publisher evidence and manual review. No automatic upgrade of OSV artifact_identity_verified. 404 is not_found_reported, other failures unknown. Yanked/deprecated metadata is retained where available.

Usage: python scripts/package_identity.py PyPI urllib3 1.26.17
Usage: python scripts/package_identity.py npm playwright 1.51.1

Examples are historical metadata query targets, not installation recommendations. No live registry test yet; 12 synthetic tests. Package mapping registry, independent review and OSV integration remain pending.

Sources: https://docs.pypi.org/api/json/ ; https://github.com/npm/registry/blob/main/docs/REGISTRY-API.md ; https://github.com/npm/registry/blob/main/docs/responses/package-metadata.md
