# Independent OSV implementation review

Reviewed on 2026-12-02 JST by a separate reviewer with no implementation role. The scope was the public OSV package/version lookup and its smoke workflow, with a separate check of registry release lookup and the gate before joined advisory queries.

- Baseline `64697e3be70a152f4506ad4efb702f6fc25ac56c` — fail-closed behavior needed corrections. The baseline passed 82 tests and four OSV smoke controls.
- Corrections — **PASS** for OSV lookup and **PASS** for registry metadata lookup and the registry gate. The reviewer checked local commit `0b2a9a78981203c0395eb0168baa5a9b67f7e6da`. Its tree `49ea503c5195571a9b4dbdc8e053afade2a51da3` is identical to the [published implementation commit](https://github.com/ludi-uni/ai-capability-map/commit/1451a7cbd8576c18349d9352718f36f416a54a3a). The independent run passed 88 tests, catalog and offline mapping validation, four OSV smoke controls and seven registry smoke controls.

| Finding | Disposition |
|---|---|
| A null continuation token or a short HTTP body could be interpreted as a completed lookup. | Termination requires an omitted token. Both OSV and registry clients reject non-200 responses and declared-length mismatches. An incomplete OSV lookup keeps earlier pages and returns `unknown` or `partial`. |
| Package matching was stricter than OSV for NuGet and crates.io, and rejected records with a supplementary Git-only affected entry. | Use the [documented name equivalences](https://google.github.io/osv.dev/post-v1-query/) and preserve [supplementary Git ranges](https://ossf.github.io/osv-schema/#separating-git-and-strict-ecosystems) when a matching package entry is present. OSV performs version matching. |
| Alias grouping compared incoming records against every accumulated group. | Group through an identifier index and weighted union with path compression. Preserve source records and transitive alias membership. |
| A future withdrawal date was treated as already effective. | Use the withdrawal timestamp relative to the recorded check time. |
| Historical positive smoke used the wrong advisory reference. | Keep the tested release, urllib3 1.26.17, and require an active record for [GHSA-g4mx-q9vg-27p4 / CVE-2023-45803](https://github.com/advisories/GHSA-g4mx-q9vg-27p4). |
| Credential wording omitted the system proxy. | The workflow explicitly passes no secrets and has read-only contents permission. Origins receive no application authentication. The underlying HTTP client may authenticate to a configured system proxy. |

The reviewer inspected [historical OSV smoke run #1](https://github.com/ludi-uni/ai-capability-map/actions/runs/46760516148), executed at `570cb09724071435c242125b9b9103990327a3db`. The artifact ZIP checksum matched its published SHA-256 `faedf92ca2b0a5cdf85d5b8e28f744161e2d15cf06dc8ea13f08f5a5b0c106b3`. All four entries passed. The positive record was for CVE-2023-45803 even though the old artifact linked a different advisory.

Public branch metadata reported no required checks or active branch rules at review time. Actions logged a Node 20 deprecation warning and ran the affected actions on Node 24. The socket timeout limits individual operations. The workflow sets a 12-minute job deadline. The reviewed lookup reports provider results for explicit targets. It does not establish safety or check installed dependencies.
