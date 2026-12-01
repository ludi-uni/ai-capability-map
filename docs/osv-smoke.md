# OSV integration smoke — separate CI

The workflow runs public, read-only OSV queries, never installs or executes a target package. No secrets, write permissions, catalog updates or release triggers. Same-repository PRs changing the OSV client/smoke files and manual dispatch can trigger it. It is separate from ordinary offline catalog validation; do not configure it as a mandatory branch protection check. The current branch protection configuration has not been verified.

Controls:
- Positive: PyPI urllib3 1.26.17, expect GHSA-v845-jxx5-vc9f or CVE-2023-45803 (https://github.com/advisories/GHSA-v845-jxx5-vc9f). A historical test target, not an installation recommendation.
- Empty-response: synthetic name and version; require complete no_matches_reported_unverified_target, never safe. This does not prove the package is nonexistent or test a verified safe package.
- Invalid syntax: reject latest locally.
- Failure: inject a synthetic timeout, require unknown and incomplete. Not an actual provider outage.

The positive and empty controls make real API requests. Other controls are local. Output captures returned records, statuses and source timestamps in a 14-day Actions artifact; it is not automatically committed or published as catalog evidence. The workflow logs the checked-out SHA (PR merge commit or selected dispatch ref). Any missing or changed expected advisory, provider failure, or nonempty synthetic result fails the smoke test and requires investigation; it does not prove a client defect. CI failure must not turn into a negative finding.

Run #20 passed offline tests on 283b8eb. The new smoke workflow has not yet been executed or independently reviewed. Artifact identity verification, a separately verified negative package control, and second-provider integration remain pending.
