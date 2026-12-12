# Research helpers

Use the [roadmap](../ROADMAP.md) for current progress and the [implementation history](implementation-history.md) for results from earlier stages.

## Offline checks

Run these commands from the repository root after installing the [development requirements](../requirements-dev.txt).

| Command | What it checks |
|---|---|
| `python scripts/catalog_coverage.py` | Validates the catalog and counts general capabilities with candidates, documented support, execution evidence and verified passes. It counts each capability once per metric. |
| `python scripts/repository_identity.py` | Validates the [repository registry](../research/repository-identities.json), checks references and reports the enabler IDs without a registered repository. |
| `python scripts/package_audit.py` | Validates the [package candidates](../research/package-candidates.json) when run without a target. |

Coverage measures direct recorded support. It does not establish what an agent can do in a given environment. A manual, procedure or hosted service may have no corresponding Git repository. Unmapped repository IDs and missing capability assessments answer different questions.

The repository identity checker also accepts `--repository owner/repo --repository-id NUMBER`. Name-only matches are unconfirmed. Review renames, transfers, conflicting names or IDs, mirrors, shared repositories and aliases before merging records. An unmatched entry alone cannot establish uniqueness.

## Optional data collection

- `python scripts/github_metadata.py owner/repo ...` reads public metadata for up to 20 repositories. It uses a 15-second request timeout, follows no redirects and sends no application token. It prints JSON without cloning or executing code. Errors produce an unknown status and a nonzero exit. Verify license details separately.
- The [package identity notes](package-identity.md) and [publisher evidence](package-publisher-evidence.md) distinguish registry metadata from checks on a specific distribution.
- The [advisory lookup notes](advisory-lookup.md) describe the OSV and GitHub reviewed sources and their limits. The [independent review](osv-independent-review-plan.md) records the checks on selected versions.
- The [weekly research workflow](weekly-research.md) compares a fixed set of targets and prepares proposed updates for review.

The [catalog validation workflow](../.github/workflows/validate.yml) runs the offline checks. Separate integration workflows exercise selected network requests. Research output does not update the catalog automatically.
