# Phase 1.1 — Batch 01 (2026-12-02)

> This report preserves the first batch's counts and open questions. See the [subsequent review of selected versions](phase1-tier1-audit.md) and [current coverage](../ROADMAP.md).

| Resource | Capability | Documented functionality | Audit status |
|---|---|---|---|
| SearXNG | C01.web-search | HTTP APIで検索結果を取得。JSON出力はインスタンス設定に依存。 | Tier 0 documented; Tier 1 partial |
| Docling | C02.document-ingestion | 文書をCLIで変換しMarkdownやJSONに出力できる。 | Tier 0 documented; Tier 1 partial |
| Qdrant | C02.semantic-search | ベクトル類似度検索をQuery APIで提供する。意味検索には適切な埋め込みが必要。 | Tier 0 documented; Tier 1 partial |
| ripgrep | C01.information-extraction | 正規表現でファイル内の一致行を再帰検索する。 | Tier 0 documented; Tier 1 partial |
| Pandoc | C20.format-conversion | 入力・出力形式を指定して文書を変換する。 | Tier 0 documented; Tier 1 partial |
| Temporal | C21.pause-resume | 障害後にワークフローの進捗を復元し継続する。任意プロセスの停止再開とは異なる。 | Tier 0 documented; Tier 1 partial |

All sources reference-only. Product license claims are scoped to the indicated component and are not source-document redistribution permissions. No versions pinned, no runtime checks, no dependency or vulnerability scan. Maintenance and public risk review pending for all six. Documentation-based scores only where a machine interface is documented. Temporal mapping is limited to durable workflow continuation. ripgrep mapping is limited to matching text lines. No blanket endorsement. This batch is a pilot, not a completed Tier 1 audit.

Existing five resources plus six candidates = 11 enablers; 11 distinct mapped general capabilities if merged. Coverage is documented support only (11/166), not verified AI execution. Next batch should prioritize uncovered capabilities and complete Tier 1 checks. The release v0.1.0 remains unchanged.

## Repository metadata snapshot (2026-12-02 JST)

Public GitHub REST metadata retrieved directly for the six repositories. All returned archived=false and disabled=false. Push dates below are UTC; recent pushes do not prove active support or secure maintenance.

| Repository | Last push UTC | GitHub-detected SPDX |
|---|---|---|
| [searxng/searxng](https://api.github.com/repos/searxng/searxng) | 2026-12-01 16:32:16 | AGPL-3.0 |
| [docling-project/docling](https://api.github.com/repos/docling-project/docling) | 2026-12-01 15:39:07 | MIT |
| [qdrant/qdrant](https://api.github.com/repos/qdrant/qdrant) | 2026-12-01 16:36:50 | Apache-2.0 |
| [BurntSushi/ripgrep](https://api.github.com/repos/BurntSushi/ripgrep) | 2026-11-24 14:57:01 | Unlicense |
| [jgm/pandoc](https://api.github.com/repos/jgm/pandoc) | 2026-12-01 04:46:34 | GPL-2.0 |
| [temporalio/temporal](https://api.github.com/repos/temporalio/temporal) | 2026-12-01 16:36:17 | MIT |

These are raw API observations, not verified SPDX expressions for the complete distribution. In particular ripgrep's earlier dual-license description is not superseded by GitHub's detected value, and Pandoc's exact license terms remain to be inspected. No automatic changes to product-license records based on API detection. Vulnerability/advisory checks are still pending. Tier 1 remains partial.

See the [Tier 1 follow-up](phase1-tier1-audit.md) for the version-scoped Pandoc license review and public source checks on Docling, Pandoc and Qdrant.
