# AI Capability Map

AIに何をさせたいかを起点に、その遂行に必要な能力と、能力を実現・補強する手段を体系化するプロジェクト。

A capability-first catalog of tools, knowledge, procedures and execution environments for AI agents.

## Purpose

- プロジェクト遂行に必要な能力を、方法論や特定のモデルから独立して定義する。
- CLI、API、MCP、Skills、知識基盤、検証環境などを能力に対応付ける。
- ツールの存在と、実際に検証された能力を区別する。
- 将来的に不足能力の診断と補強手段の発見を支援する。

## Status

能力分類 v0.5（6グループ・23領域・166一般能力）、専門分野分類 v0.1（15領域・60下位分野）、能力評価 v0.1 はいずれも草案です。CLI、[Web版](https://ludi-uni.github.io/ai-capability-map/)、オフライン閲覧サイト、ローカルMCPで同じカタログを検索できます。

一般能力**166件すべて**に説明・入出力・検証条件・リスクと、資料に基づく対応手段を1件ずつ登録しました。能力間の関連は229件、重複を除いた手段は127件です。手段にはソフトウェアやサービスのほか、手順書や仕様書も含みます。

**166件の評価はすべて資料確認（E1）までで、動作は未検証です。** 資料で確認できた範囲は能力によって異なります。例えば、作業分解の手順書から分解方法を学べても、作業が自動で割り当てられるとは限りません。

Web版では[能力一覧](https://ludi-uni.github.io/ai-capability-map/#view=capabilities)の「能力の詳細」から関連先と参照元をたどれます。手段の種類は検索結果に、確認条件や出典は「評価の詳細」に表示されます。

| 調査 | 対象と判断例 |
|---|---|
| [4.3a 初回の12件](docs/phase4-3a-catalog-enrichment-pilot.md) | 文書取り込み、意味検索、ブラウザ操作などをどう定義するか |
| [4.3b 似た能力の区別](docs/phase4-3b-capability-boundaries.md) | 出典をたどることと、資料を根拠に採用できるか判断することの違い |
| [4.3c 対応手段のある能力](docs/phase4-3c-mapped-capabilities.md) | 画像編集に対応するという記録から、新規生成についても判断できるか |
| [4.3d 関連先の26件](docs/phase4-3d-related-capabilities.md) | 承認と権限、差分と変更履歴など、関連する能力の使い分け |
| [4.3e 要求分析と計画の13件](docs/phase4-3e-requirements-and-planning.md) | 週次集計の依頼から成功条件・工数・工程を決め、遅れが生じたときに再計画する例 |
| [4.3f 残る100件と全体検証](docs/phase4-3f-index.md) | 探索、設計、制作、運用、協働など8分野の定義根拠と、実際に確認できた範囲 |
| [第3回の対応付け 149件](docs/phase1-batch-03.md) | 各手段で何ができると資料に書かれているか、適用条件と未確認事項は何か |

## 検索を試す

リポジトリのルートで実行します。CLI検索とHTML生成にはPython 3.12の標準ライブラリだけを使います。

```sh
python scripts/search.py "Qdrant ベクトル検索"
python scripts/search.py "Playwright ブラウザ" --format json
python scripts/search.py "OCR Tesseract"
python scripts/search.py "WBS NASA" --enabler-type procedure
python scripts/search.py "Gherkin 試験設計" --enabler-type knowledge
python scripts/build_site.py --output dist/index.html
```

最初の検索では、意味検索（`C02.semantic-search`）に対応するQdrantの記録が見つかります。`support: E1` は資料で機能を確認したこと、`outcome: not_tested` は動作試験の結果が未記録であることを示します。

`type` は手段の種類です。Tesseract OCR は実行、NASAの作業分解ハンドブックは手順、Gherkinのシナリオ記述ガイドは知識に分類しています。`--min-support E2` を指定すると、資料確認までの候補は除外されます。HTML版は生成した `dist/index.html` をブラウザで開いてください。

[検索条件・Web版・MCPの使い方](docs/capability-search.md) · [Codex接続の確認手順](docs/codex-qualification.md)

## Reference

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

[Catalog research protocol](docs/catalog-research-protocol.md) · [Batch 01](docs/phase1-batch-01.md) · [Batch 02](docs/phase1-batch-02.md) · [Batch 03](docs/phase1-batch-03.md) · [Tier 1 follow-up](docs/phase1-tier1-audit.md). All 166 general capabilities have a documented example. Execution remains untested and Tier 1 checks are partial.

## Phase 2

[Weekly research snapshot and diff](docs/weekly-research.md)
