# Scenario validation — Phase 0 (2026-12-01)

## Scope and result

Capability Taxonomy v0.4, Domain Taxonomy v0.1, Assessment v0.1を対象とする机上分類試験。実際のツール実行・AIの成功率測定ではない。分類可能性、粒度、境界、専門分野の独立性、評価可能性、拡張性を確認した。

| Scenario | Domains | Representative mappings | Result |
|---|---|---|---|
| S01 Webアプリ | D01 D09 | C03 要求、C08 UI/API設計、C09 コード、C19 版管理、C10 ブラウザ、C11 画面観測、C13 試験、C14 配布、C15 監視 | PASS |
| S02 電子回路・PCB | D03 D04 | C01 部品探索、C05 選定、C08 回路設計・解析、C09 PCB、C13 ERC/DRC、C14 製造出力、C07 調達、C11 測定 | PASS |
| S03 映像制作 | D09 D10 D11 | C04 概念、C09 台本・画像・音声・映像、C20 統合、C11 フレーム観測、C13 同期・品質、C14 出力 | PASS |
| S04 学術研究 | D02 D06 | C01 文献・出典、C02 知識関係、C04 仮説、C08 モデル、C13 実験・再現性、C11 測定、C12 統計、C09 論文 | PARTIAL |
| S05 新規事業 | D13 D14 D02 | C03 課題、C01 競合、C23 顧客、C04 価値、C05 収益性、C07 原価、C09 MVP、C17 法的条件、C13 需要検証 | PARTIAL |
| S06 AI基盤 | D01 | C06 分解、C16 委任、C18 探索、C02 文脈、C21 状態・制約・並列・停止、C17 承認、C22 隔離、C13 独立検収 | PARTIAL |
| S07 物理試作 | D04 D03 | C11 寸法、C08 CAD・解析、C09 形状・製造、C14 出力、C10 機器操作、C13 検査、C18 改善 | PASS |

7シナリオ、4 PASS、3 PARTIAL。23領域の追加は不要と暫定判断。全能力・全作業の網羅性を証明したものではない。PASSにも専門化の余地がある。

## Adopted changes

- C01 根拠・知見の統合、C04 仮説形成、C10 実行環境の構築・初期化、C12 データ品質検査、C21 実行前提条件の確認を追加。161→166一般能力、v0.5。
- C13 試験設計の定義に実験計画を含める（項目数変更なし）。
- 財務予測、価格設計、コード構造解析、リファクタリング、アクセシビリティ検証、時間軸・同期検証は専門能力候補。現時点で個別レコード化しない。
- Domain適用状態 specific / cross-domain / unknown を追加。15大分類・60下位分野を維持。
- 評価軸のN/AとUnknownを区別し、適用条件を記録する。証拠は能力・評価項目・版・実行条件・個別主張に関連付ける。

## Assessment applicability trial

| Axis | Browser automation | Circuit simulation | Research procedure | Literature |
|---|---|---|---|---|
| Accessibility | Applicable | Applicable | Applicable | Applicable |
| Expressiveness | Applicable | Applicable | Conditional | N/A |
| Observability | Applicable | Applicable | Conditional | N/A |
| Verifiability | Applicable | Applicable | Conditional | Conditional |
| Automation | Applicable | Applicable | Conditional | N/A |
| Composability | Applicable | Applicable | Applicable | Applicable |
| Recoverability | Applicable | Applicable | N/A | N/A |

想定用途の適用可否のみ。実際の評価値・証拠水準は付与しない。起動確認を全機能の検証と見なさない。物理操作や主観的品質は分類できても無人実行・客観的判定を保証しない。

## 検証当時の次工程

初期分類を収束させ、JSON Schema設計へ進む。評価尺度の実データによる試行、正式ID、出典・ライセンス確認は残る。Profile・産業分類・総合ランキングは対象外。

その後、[データモデルとスキーマ](data-model.md)、[IDの方針](catalog-id-policy.md)、[実データでの評価試行](catalog-pilot.md)を整備した。現在の調査範囲と残る課題は[ロードマップ](../ROADMAP.md)を参照。
