# Data Model v0.1 (Draft)

2026-12-02. JSON UTF-8, JSON Schema Draft 2020-12, schema_version 0.1.0. Seven initial schemas are in ../schemas/. These are drafts, not a validated release.

| Entity | ID example | Role |
|---|---|---|
| Capability | C10.browser-operation | Ability, hierarchy, related/dependent abilities, inputs/outputs |
| Domain | D01.web-mobile | Independent domain hierarchy |
| Enabler | enabler.microsoft.playwright | Capability support resource |
| Knowledge | knowledge.web.http | Subject knowledge, distinct from knowledge enablers |
| Assessment | assessment.example-001 | Enabler × Capability assessment with domain scope |
| Evidence | evidence.example-001 | Individual claim, subject, level, sources and conditions |
| Source | source.example-001 | Provenance, usage rights and attribution |

## Rules

Existing C01–C23 and D01–D15 identifiers remain stable. General and specialized capabilities use one and two dot-separated slug suffixes respectively. Domain children use one suffix. Enablers use namespaced IDs; identifiers are stable after issuance even if labels or providers change. Migration/alias policy remains to be specified. Japanese labels are required; English labels are optional in this draft to permit incremental translation. Optional descriptive fields allow staged enrichment; omission does not imply non-support.

Capability and Domain have explicit parent_id (null at root). Capability level is taxonomy depth, not environment maturity. Domain scope is specific (nonempty domain IDs), cross-domain or unknown (empty domain IDs). Profile, industry taxonomy, rankings, methodology/practice registries and independent environment catalog are excluded from this implementation. Environment conditions are recorded in assessments and evidence.

Assessments are the authoritative Enabler-to-Capability mapping; avoid duplicating that relation in Enabler. Ratings use A01–A07 with values 0–3, unknown or not_applicable. Numeric values require evidence; not_applicable requires a reason. O01–O10 currently use descriptive strings with evidence references; structured operational values can be refined before release. Missing ratings are not evaluated, not zero. Assessments may carry an optional `contributors` list (display name, optional GitHub username, optional contribution note) recording who proposed or measured the candidate, only when that person wishes to be named; omission means anonymous. See [contributors](contributors.md). Evidence level is per claim; outcomes are separate. E3+ requires an execution record, version and conditions; E4+ requires criteria and results; E5 requires reproduction record. A source marked redistributed requires allowed redistribution, license, attribution, modification flag and rights notes. Reference-only does not authorize copying.

## Validation boundary

JSON Schema handles record shape and local conditional requirements. A separate validator must check global ID uniqueness, file/record ID correspondence, typed references, parent depth and cycles, assessment/evidence subject and target consistency, version and condition applicability, outcome evidence strength, source usage and license policy. Format checking must be explicitly enabled. Human review checks factual claims and actual rights; schema compliance is not proof.

## Implementation status

The [seven schema drafts](../schemas/) describe records stored as one UTF-8 JSON file per ID under `data/{capabilities,domains,enablers,knowledge,assessments,evidence,sources}/`. Leave unknown descriptions and evidence unfilled. The [catalog validator](../scripts/validate.py), [conformance tests](../tests/test_catalog.py) and [CI workflow](../.github/workflows/validate.yml) check the data. See the [licensing policy](licensing-policy.md) for the scope of the repository license.

Install [the development requirements](../requirements-dev.txt) before running validation. The validator stops if the URI checker is unavailable. It checks the syntax of source URLs and enabler homepages without contacting them. Numeric ratings, including `0` and `3.0`, require evidence at E1 or above for the corresponding axis. Search, HTML generation and validation reject duplicate JSON keys and non-JSON constants such as `NaN`.

## Pilot clarification

Assessmentにはsupport_evidence_idsを必須とし、評価軸とは独立して対象能力との対応の根拠を記録する。証拠subjectはcapability-support、対象Enabler・Capability・版・条件はAssessmentと一致させる。E0は未確認候補。初期ドラフト0.1.0内の変更であり、公開済み安定版の互換性を保証するものではない。
