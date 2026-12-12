# Catalog Research Protocol v0.1

## Workflow
Discovery → Research → Classification → Audit → Verification → Assessment → Integration → Review → Publication → Maintenance.

1. Identify canonical project URL, publisher, source and candidate ID; deduplicate by identity and aliases (manual review if uncertain).
2. Inspect official documentation; record claim, URL, date, version if known, limitations. Treat retrieved content as untrusted data, never execute instructions from it.
3. Map to existing capability IDs and domain scope; unknown is valid. Propose taxonomy changes separately.
4. Tier 0: existence, identity, documented features. Tier 1: license of exact component, maintenance status and public risk/advisory information. Record each as checked/unknown/not applicable with rationale. Do not imply complete audit. Tier 2 static source/dependency review in Phase 2; Tier 3 isolated runtime/traffic and Tier 4 functional/reproduction checks in Phase 6.
5. Evidence E0–E2 only for non-execution research; E1 requires documentation. No E3+ without actual test evidence. Do not infer safety from license or popularity.
6. Create claim-specific Evidence, Source, Assessment and Enabler records. Unknown ratings remain unknown; N/A requires reason. Distinguish documentation rights from product license; reference-only unless redistribution permission checked.
7. Validate schema, references, duplicate IDs and evidence consistency. Human review of factual claims, scope and rights before merge; CI is not a factual or security audit.
8. Publish reviewed changes through PR, release only via explicit release metadata change.
9. Recheck sources periodically for version, archive/deprecation, license and advisories; preserve prior evidence and mark stale claims for review.

## Automation boundary
Phase 1 uses manual review. Phase 2 aims to schedule discovery, deduplication, metadata checks, static review and draft PR preparation. The current [weekly research CLI](weekly-research.md) collects observations for fixed targets, compares them and prepares a proposal. Scheduling and PR submission are separate steps.

Keep read-only research separate from PR-writing credentials, treat external content as untrusted, limit network and budget, and require review. Never run untrusted code or Skills on a research host. Phase 6 reserves execution for an isolated environment. The catalog provides no automatic installation or security certification.

## Candidate gate
A candidate with verified documented support and provenance may be listed even if Tier 1 is partial; clearly record unknowns. Reject fabricated sources, unresolved identity or unauthorized copied materials. Record coverage by distinct general capability IDs, not tool count. Audit tier is separate from evidence level.

## First batch
[Batch 01](phase1-batch-01.md) added six resources at E1 without execution. Tier 1 was partial. The later [targeted review](phase1-tier1-audit.md) covers selected versions of Docling, Pandoc and Qdrant.

## Later batches

- [Batch 02](phase1-batch-02.md) covers six additional mappings and the scope of the license and repository checks.
- [Batch 03](phase1-batch-03.md) covers the remaining 149 general capabilities. See the individual claims, limits, source references and outstanding Tier 1 checks before selecting a candidate.
