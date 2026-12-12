# Capability Assessment v0.1 (Draft)

2026-12-01 — 暫定採用。Capability（能力の定義）、Enabler（補強手段）、Effective Capability（特定のAI実行環境で発揮できる能力）を区別する。

## A — Capability Support

原則としてEnabler × Capabilityの組み合わせを評価する。0は確認された非対応、Unknownは未確認、N/Aは対象外。各値の根拠と評価条件を記録する。総合点やランキングは提供しない。

| ID | Axis | 0 | 1 | 2 | 3 |
|---|---|---|---|---|---|
| A01 | Accessibility | 利用手段なし | 人間を介す | GUI等による間接利用 | CLI/API等による機械的利用 |
| A02 | Expressiveness | 対象能力を指定不可 | 固定操作 | 主要条件を指定 | 詳細な条件・手順を指定 |
| A03 | Observability | 結果取得不可 | 限定的な結果 | 実行結果を取得 | 構造化状態・結果・ログ |
| A04 | Verifiability | 検証手段なし | 主観的確認のみ | 外部手段で客観的検証 | 機械的検証手段を備える |
| A05 | Automation | 手動のみ | 頻繁な人間介入 | 一部介入を除き自動化 | 許可範囲内で無人実行 |
| A06 | Composability | 外部連携不可 | 手動受け渡し | ファイル等で連携 | 標準形式・API等で直接連携 |
| A07 | Recoverability | 復旧手段なし | 手動復旧 | エラー検出・再試行等 | チェックポイント・復元等 |

CLI/APIが存在することだけで対象能力を高評価にしない。KnowledgeやProcedureなどには一部評価軸が適用されない場合がある。

## B — Evidence Level

| Level | Name | Definition |
|---|---|---|
| E0 | Discovered | 名称・URL等を発見、機能未確認 |
| E1 | Documented | 公式資料等に機能の記載を確認 |
| E2 | Inspected | ソース・実装情報から機能を確認 |
| E3 | Executed | 特定環境で実行した証拠がある |
| E4 | Verified | 明示した成功条件との照合を実施 |
| E5 | Reproduced | 独立再試験等で評価結果の再現を確認 |

証拠水準と試験結果（PASS、FAIL、PARTIAL、NOT_TESTED）は独立して記録する。FAILでも十分な証拠があり得る。E2はE3以上の必須前提ではなく、クローズドソースも実行試験で評価できる。証拠は対象の能力・版・環境・条件に限定され、安全性や一般的な品質を保証しない。

週次Web調査は原則E0–E1、実装の確認がある場合のみE2。E3以上には実行証拠、E4には成功条件・照合結果、E5には独立した再試験等の証拠を要求する。各評価軸にも根拠を対応付け、単一の実行証拠から別の特性まで実証済みと推定しない。

## C — Operational Characteristics

数値による優劣ではなく、事実と条件を記録する。能力領域C01–C23とのID衝突を避けるため、運用特性の識別子は O01–O10 とする。

| ID | Field | Description |
|---|---|---|
| O01 | Interface | CLI、API、MCP、GUI、SDK等 |
| O02 | Environment | OS、CPU、GPU、依存ソフトウェア |
| O03 | Deployment | ローカル、クラウド、セルフホスト |
| O04 | Cost | 無料、有料、従量課金、実行費用 |
| O05 | License | 利用・改変・商用利用・再配布条件 |
| O06 | Maintenance | 更新・サポート・廃止状況 |
| O07 | Permissions | 必要なアクセス権限 |
| O08 | Side Effects | 書き込み、削除、外部送信等 |
| O09 | Privacy | データの外部送信・保存 |
| O10 | Isolation | 隔離実行・権限制限 |

提供元の宣言のみの場合はその旨を記録し、安全性の保証として扱わない。不明な値は推測しない。

## Effective capability maturity

特定AI・環境・権限・作業条件に対する成熟度であり、Enabler単体のスコアではない。分類階層とも独立する。L0=未対応、L1=推論・提案のみ、L2=外部ツール実行、L3=結果観測、L4=成功条件検証、L5=許可範囲内で実行・検証・修正が可能。未評価とL0を区別する。環境全体の診断はPhase 5候補。

## Data requirements

Enabler参照、Capability参照、各評価軸の値・根拠、証拠水準・結果、出典URL、確認日、対象バージョン、実行条件、必要に応じて試験条件・結果・証拠参照、運用特性を記録する。フィールド名とIDは[データモデル](data-model.md)と[JSON Schemaの草案](../schemas/)を参照する。架空の評価例を実データとして登録しない。

## Lifecycle and scope

探索 → 分類 → 根拠付き公開情報評価 → 更新候補PR → CI検査 → 人間による承認・公開。隔離実行によるE3–E5の検証はPhase 6。総合ランキングとProfile管理は対象外。

## References and limitations

OSWorld、METR、MCP tool annotations、NIST AI RMF、ISO/IEC 25010を設計上の参考とした独自の尺度。評価者間一致、評価尺度の妥当性、実ツールの動作・安全性は未検証。保存時の出典独立再検証は行っていない。

- https://os-world.github.io/
- https://osworld-v2.xlang.ai/
- https://metr.org/time-horizons/
- https://modelcontextprotocol.io/
- https://www.nist.gov/itl/ai-risk-management-framework
- https://www.iso.org/standard/78176.html

## Scenario validation clarification

各軸の適用条件を記録し、N/Aには対象外の理由を付ける。Unknownは未確認。証拠は個別の主張・評価項目・能力・対象版・実行条件を明示する。起動成功だけでは機能全体を検証したことにならない。[シナリオによる机上検証](scenario-validation.md)の後、[実データ5件の初期試行](catalog-pilot.md)を行った。評価尺度の妥当性や実行結果は引き続き未検証である。
