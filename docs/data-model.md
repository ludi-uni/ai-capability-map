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

Assessments are the authoritative Enabler-to-Capability mapping; avoid duplicating that relation in Enabler. Ratings use A01–A07 with values 0–3, unknown or not_applicable. Numeric values require evidence; not_applicable requires a reason. O01–O10 currently use descriptive strings with evidence references; structured operational values can be refined before release. Missing ratings are not evaluated, not zero. Evidence level is per claim; outcomes are separate. E3+ requires an execution record, version and conditions; E4+ requires criteria and results; E5 requires reproduction record. A source marked redistributed requires allowed redistribution, license, attribution, modification flag and rights notes. Reference-only does not authorize copying.

## Validation boundary

JSON Schema handles record shape and local conditional requirements. A separate validator must check global ID uniqueness, file/record ID correspondence, typed references, parent depth and cycles, assessment/evidence subject and target consistency, version and condition applicability, outcome evidence strength, source usage and license policy. Format checking must be explicitly enabled. Human review checks factual claims and actual rights; schema compliance is not proof.

## Implementation status

Seven schema drafts created. No real catalog data, fixtures, validator, CI or schema conformance tests yet. No license applied. The intended layout is data/{capabilities,domains,enablers,knowledge,assessments,evidence,sources}/ with one JSON record per file, plus examples/, scripts/, tests/ and GitHub Actions. Next: confirm field semantics, build fixtures and validator, migrate the 23 areas/166 general capabilities and 15 areas/60 subdomains, test and review. Do not invent English definitions or evidence to fill missing fields.

## Pilot clarification

Assessmentにはsupport_evidence_idsを必須とし、評価軸とは独立して対象能力との対応の根拠を記録する。証拠subjectはcapability-support、対象Enabler・Capability・版・条件はAssessmentと一致させる。E0は未確認候補。初期ドラフト0.1.0内の変更であり、公開済み安定版の互換性を保証するものではない。
