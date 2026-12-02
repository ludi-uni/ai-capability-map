# AI Capability Map

AIに何をさせたいかを起点に、その遂行に必要な能力と、能力を実現・補強する手段を体系化するプロジェクト。

A capability-first catalog of tools, knowledge, procedures and execution environments for AI agents.

## Purpose

- プロジェクト遂行に必要な能力を、方法論や特定のモデルから独立して定義する。
- CLI、API、MCP、Skills、知識基盤、検証環境などを能力に対応付ける。
- ツールの存在と、実際に検証された能力を区別する。
- 将来的に不足能力の診断と補強手段の発見を支援する。

## Status

Phase 0: capability taxonomy v0.5 (draft), 23 capability areas in 6 groups and 166 general capabilities. Domain Taxonomy v0.1 (15 areas, 60 subdomains) and Capability Assessment v0.1 are also adopted as drafts. Completeness and evaluation validity are not established. Seven initial JSON Schema drafts (v0.1.0) have been added; 264 draft machine-readable taxonomy records have been prepared; the validator and initial conformance tests passed CI Run #6; five reference-only pilot enablers are included as drafts.

- [Capability taxonomy](docs/capability-taxonomy.md)
- [General capabilities](docs/general-capabilities.md)
- [Domain taxonomy](docs/domain-taxonomy.md)
- [Capability assessment](docs/capability-assessment.md)
- [Scenario validation](docs/scenario-validation.md)
- [Data model v0.1](docs/data-model.md)
- [JSON Schema drafts](schemas/)
- [License](LICENSE)
- [Licensing policy](docs/licensing-policy.md)
- [Catalog pilot](docs/catalog-pilot.md)
- [Capability data](data/capabilities/)
- [Domain data](data/domains/)
- [Methodology research](docs/methodology-research.md)
- [Cross-framework research](docs/cross-framework-research.md)
- [Research decisions and licensing proposal](docs/research-decisions.md)
- [Detailed roadmap](ROADMAP.md)

## Roadmap

0. 能力分類体系の策定
1. 初期ツールカタログ
2. 週次調査と更新候補PRの生成
3. 検索・閲覧サイト
4. API / MCP
5. 能力不足診断と推薦
6. 隔離環境での動作検証

## Principles

Capability-first, model-agnostic, evidence-aware, human-governed.

公開データと実行基盤を分離し、各フェーズで独立して利用可能な成果物を目指す。独自成果物はApache-2.0。第三者資料・登録ツールは各自の条件に従う。詳細は [Licensing policy](docs/licensing-policy.md)。

## Local validation

Run `python -m pip install -r requirements-dev.txt`, then `python -m unittest discover -s tests -v` and `python scripts/validate.py`. The validator checks structure and selected cross-record constraints, not factual correctness, safety or rights. No tools from the catalog are installed or executed.

## Releases

[Release process](docs/release-process.md) · [Releases](https://github.com/ludi-uni/ai-capability-map/releases). [v0.1.0 prerelease](https://github.com/ludi-uni/ai-capability-map/releases/tag/v0.1.0) published.

## Phase 1

[Catalog research protocol](docs/catalog-research-protocol.md) · [Batch 01](docs/phase1-batch-01.md) · [Batch 02](docs/phase1-batch-02.md) · [Tier 1 follow-up](docs/phase1-tier1-audit.md). The two batches document support for additional capabilities. Tier 1 checks remain partial.

## Phase 2

[Weekly research snapshot and diff](docs/weekly-research.md)
