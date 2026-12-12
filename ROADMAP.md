# Roadmap

各フェーズで独立して利用可能な成果物を公開する。全段階は計画であり、完了を示すものではない。

## Phase 0 — Taxonomy

- [x] 主要方法論の一次整理
- [x] 共通能力の暫定大分類
- [x] 既存能力体系との一次比較
- [x] 代表項目照合・分類境界の整理（初期調査の終了判断）
- [x] 23領域 v0.3 の暫定採用
- [x] 初期5件の出典ページ確認、外部資料はreference-only
- [ ] 過去の参考文献の追加確認・外部データ取り込み時の個別権利確認
- [x] 下位能力の初期分類（161項目、v0.4暫定採用）
- [x] 専門分野の初期分類（15大分類・60下位分野、Domain Taxonomy v0.1）
- [x] 7シナリオによる初期机上検証（4 PASS、3 PARTIAL）
- [x] v0.5 改訂（166一般能力）
- [x] 評価基準と検証証拠の初期定義（Capability Assessment v0.1）
- [x] 実データによる初期評価試行（5件、E1のみ）
- [x] データモデル・7種類のJSON Schema初期案（v0.1.0）
- [x] 初回スキーマ適合性試験（PR #1 Run #3成功）
- [x] 変更後の再検証（Run #5成功）
- [x] 能力・専門分野のJSON化（264暫定レコード）
- [x] 参照整合性Validator初期実装
- [x] Validator初回CI成功（Run #3）
- [x] 改訂後のCI成功確認（Run #5）
- [x] ライセンス正式決定（Apache-2.0、独自成果物のみ）
- [x] 最終CI Run #6成功・PR #1マージ
- [x] 自動リリースワークフロー設定
- [x] v0.1.0 prerelease の公開確認

## Subsequent phases

1. 初期ツールカタログ
2. 週次調査・更新候補PR・CIによる検査
3. 検索・閲覧サイト
4. API / MCP
5. 能力不足診断・推薦
6. 隔離された動作検証環境

## Infrastructure

GitHubを公開データの正本とし、OCIを調査・処理基盤の候補とする。初期段階では静的データを優先し、サービス運用を必須にしない。自動更新は未導入。候補は出典付きでPR化し、人間による承認を経て公開する。

次の主軸はPhase 1カタログ収集。Profile・総合ランキングは対象外とする。詳細は [Research decisions](docs/research-decisions.md)。

## Phase 1.1

- [x] Catalog Research Protocol v0.1 初期策定
- [x] Batch 01: 6件の公開情報調査（Tier 1部分完了）
- [x] 初回6件のGitHubメタデータ確認（保守状況の参考情報）
- [ ] Tier 1公開リスク情報・正確なライセンス条件の確認
- [x] カバレッジ集計・メタデータ収集スクリプト初期実装
- [x] 追加テスト・CI成功確認（Run #14）
- [x] リポジトリ識別・重複候補検出初期実装（8件のID確認）
- [x] 識別機能のCI確認（Run #16）
- [x] OSV照合クライアント初期実装・合成テスト追加
- [x] OSV初回CI（Run #18）
- [x] OSV自己レビュー・修正初期実装
- [x] 修正後のオフラインCI（Run #20）
- [x] OSV実通信スモーク試験・独立ワークフロー追加
- [x] 実通信結果確認（OSV Run #1、4対照PASS）
- [x] 独立レビュー手順・証拠の記録
- [x] OSV照会・配布レジストリ照会の独立レビューと指摘修正（[検証結果](docs/osv-independent-review-plan.md)）
- [x] PyPI/npm配布メタデータ照合初期実装
- [x] 通常CI Run #24のテスト用Mock不備を修正（Run #26で再検証）
- [x] PyPI/npm実通信スモーク試験追加
- [x] 修正後の通常CI #26・レジストリ実通信 #1・OSV #3 PASS
- [x] 公式文書に基づく配布候補4件・連結照合初期実装
- [x] 連結照合オフラインCI #28 PASS
- [x] 連結照合実通信試験追加
- [x] PyPIのレジストリ→OSV連結実通信確認（Joined advisory smoke #3）
- [x] 配布候補4件の公式文書・レジストリ・公開設定の照合（[証拠](docs/package-publisher-evidence.md)）
- [x] 配布ファイル4件のハッシュ照合と、来歴情報がある3件の署名検証（[検証結果](docs/package-publisher-evidence.md#artifact-checks)）
- [x] GitHub Advisory reviewed照合初期実装
- [x] GitHub Advisory CI・単体実通信結果確認（Validate catalog #33、Joined advisory smoke #3）
- [x] レジストリ確認済みバージョンに対するOSV・GitHub Advisoryの一括照会
- [x] npm のスコープ付きパッケージを一括照会の実通信試験に追加
- [x] Batch 01 の CI・マージ（PR #3）
- [x] Batch 02 の6能力に対応する手段と出典を記録（[調査結果](docs/phase1-batch-02.md)）
- [x] Batch 03 で残る149能力の対応例と出典を記録。一般能力166件すべてが資料確認（E1）まで到達（[調査結果と未確認事項](docs/phase1-batch-03.md)）
- [x] Docling・Pandoc・Qdrant の版を固定した Tier 1 調査と手動再照会（[調査結果](docs/phase1-tier1-audit.md)）
- [ ] 残り候補の調査

## Phase 2

- [x] Tier 1 の再調査対象を固定した取得・差分 CLI（[実行方法](docs/weekly-research.md)）
- [x] スナップショット差分からレビュー用更新候補を生成（[実行方法](docs/weekly-research.md#更新候補を生成する)）
- [x] 週次タスク用の比較基準とドラフト PR の生成計画（[実行方法](docs/weekly-research.md#週次実行とドラフト-pr)）
