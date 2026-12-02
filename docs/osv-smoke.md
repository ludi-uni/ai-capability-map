# OSV integration smoke — separate CI

The workflow runs public, read-only OSV queries. It does not install or execute a target package. The job explicitly supplies no secrets and uses read-only repository permissions. Same-repository PRs changing the OSV client or smoke files and manual dispatch can trigger it. It is separate from ordinary offline catalog validation. Python uses the system proxy configuration, which can supply proxy authentication.

Controls:
- Positive: PyPI urllib3 1.26.17, expect an active record for [GHSA-g4mx-q9vg-27p4 / CVE-2023-45803](https://github.com/advisories/GHSA-g4mx-q9vg-27p4). A historical metadata query target.
- Empty-response: synthetic name and version; require complete no_matches_reported_unverified_target, never safe. This does not prove the package is nonexistent or test a verified safe package.
- Invalid syntax: reject latest locally.
- Failure: inject a synthetic timeout, require unknown and incomplete. Not an actual provider outage.

The positive and empty controls make real API requests. Other controls are local. Output captures returned records, statuses and source timestamps in a 14-day Actions artifact; it is not automatically committed or published as catalog evidence. The workflow logs the checked-out SHA (PR merge commit or selected dispatch ref). Any missing or changed expected advisory, provider failure, or nonempty synthetic result fails the smoke test and requires investigation; it does not prove a client defect. CI failure must not turn into a negative finding.

See the [independent review record](osv-independent-review-plan.md) for the original run, the evidence artifact and the correction to the positive control.
