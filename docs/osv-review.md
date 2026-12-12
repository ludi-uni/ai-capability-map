# OSV self-review (2026-12-02)

> This records the initial findings. The [later independent review](osv-independent-review-plan.md) reports the corrections and integration test results.

Run #18 passed initial synthetic tests. This is a self-review, not an independent audit.

| Finding | Action |
|---|---|
| V01 package/version existence not established | Empty results renamed no_matches_reported_unverified_target; artifact_identity_verified always false. Registry verification remains pending. |
| V02 duplicate JSON keys/non-JSON constants | Reject. |
| V03 response package mismatch | Require at least one matching affected package per record; PyPI name normalization only, other ecosystems exact. Legitimate aliases may fail closed. |
| V04 truncated HTTP response | Catch HTTPException; retain earlier pages. |
| V05 malformed withdrawal | Require UTC timestamp string and parse date; malformed data fails closed. |
| V06 resource consumption | Cap records at 3000 and aliases per record at 128; quadratic grouping still exists, further optimization pending. |

OSV official API documents fuzzy version matching and token-only pages: https://google.github.io/osv.dev/post-v1-query/. OSV format: https://ossf.github.io/osv-schema/. The client does not verify artifact existence, actual installed dependencies or version matching independently. The stricter package checks may reject legitimate records; unknown is preferable to a false negative.

Eight additional synthetic tests. A dedicated opt-in network test is proposed but not yet executed. No catalog tool vulnerability claims. No independent reviewer engaged yet.
