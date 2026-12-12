# 初期実装と検証の履歴

[現在の計画と進捗](../ROADMAP.md) · [文書案内](README.md)

2026年12月12日時点の[旧ロードマップ](https://github.com/ludi-uni/ai-capability-map/blob/320e71ac4ae929aec920631c72597be3f898d3ce/ROADMAP.md)にあった完了項目を、当時の調査範囲やCIの実行番号とともに残した。件数は各作業の実施時点のもの。未完了の作業は現在のロードマップで管理する。

## Phase 0　分類とデータモデル

- 主要方法論の一次整理
- 共通能力の暫定大分類
- 既存能力体系との一次比較
- 代表項目照合・分類境界の整理（初期調査の終了判断）
- 23領域 v0.3 の暫定採用
- 初期5件の出典ページ確認、外部資料はreference-only
- 下位能力の初期分類（161項目、v0.4暫定採用）
- 専門分野の初期分類（15大分類・60下位分野、Domain Taxonomy v0.1）
- 7シナリオによる初期机上検証（4 PASS、3 PARTIAL）
- v0.5 改訂（166一般能力）
- 評価基準と検証証拠の初期定義（Capability Assessment v0.1）
- 実データによる初期評価試行（5件、E1のみ）
- データモデル・7種類のJSON Schema初期案（v0.1.0）
- 初回スキーマ適合性試験（PR #1 Run #3成功）
- 変更後の再検証（Run #5成功）
- 能力・専門分野のJSON化（264暫定レコード）
- 参照整合性Validator初期実装
- Validator初回CI成功（Run #3）
- 改訂後のCI成功確認（Run #5）
- ライセンス正式決定（Apache-2.0、独自成果物のみ）
- 最終CI Run #6成功・PR #1マージ
- 自動リリースワークフロー設定
- v0.1.0 prerelease の公開確認

## Phase 1　調査手順とカタログの整備

- Catalog Research Protocol v0.1 初期策定
- Batch 01: 6件の公開情報調査（Tier 1部分完了）
- 初回6件のGitHubメタデータ確認（保守状況の参考情報）
- カバレッジ集計・メタデータ収集スクリプト初期実装
- 追加テスト・CI成功確認（Run #14）
- リポジトリ識別・重複候補検出初期実装（8件のID確認）
- 識別機能のCI確認（Run #16）
- OSV照合クライアント初期実装・合成テスト追加
- OSV初回CI（Run #18）
- OSV自己レビュー・修正初期実装
- 修正後のオフラインCI（Run #20）
- OSV実通信スモーク試験・独立ワークフロー追加
- 実通信結果確認（OSV Run #1、4対照PASS）
- 独立レビュー手順・証拠の記録
- OSV照会・配布レジストリ照会の独立レビューと指摘修正（[検証結果](osv-independent-review-plan.md)）
- PyPI/npm配布メタデータ照合初期実装
- 通常CI Run #24のテスト用Mock不備を修正（Run #26で再検証）
- PyPI/npm実通信スモーク試験追加
- 修正後の通常CI #26・レジストリ実通信 #1・OSV #3 PASS
- 公式文書に基づく配布候補4件・連結照合初期実装
- 連結照合オフラインCI #28 PASS
- 連結照合実通信試験追加
- PyPIのレジストリ→OSV連結実通信確認（Joined advisory smoke #3）
- 配布候補4件の公式文書・レジストリ・公開設定の照合（[証拠](package-publisher-evidence.md)）
- 配布ファイル4件のハッシュ照合と、来歴情報がある3件の署名検証（[検証結果](package-publisher-evidence.md#artifact-checks)）
- GitHub Advisory reviewed照合初期実装
- GitHub Advisory CI・単体実通信結果確認（Validate catalog #33、Joined advisory smoke #3）
- レジストリ確認済みバージョンに対するOSV・GitHub Advisoryの一括照会
- npm のスコープ付きパッケージを一括照会の実通信試験に追加
- Batch 01 の CI・マージ（PR #3）
- Batch 02 の6能力に対応する手段と出典を記録（[調査結果](phase1-batch-02.md)）
- Batch 03 で残る149能力の対応例と出典を記録。一般能力166件すべてが資料確認（E1）まで到達（[調査結果と未確認事項](phase1-batch-03.md)）
- Docling・Pandoc・Qdrant の版を固定した Tier 1 調査と手動再照会（[調査結果](phase1-tier1-audit.md)）

## Phase 2　更新候補の準備

- Tier 1 の再調査対象を固定した取得・差分 CLI（[実行方法](weekly-research.md)）
- スナップショット差分からレビュー用更新候補を生成（[実行方法](weekly-research.md#更新候補を生成する)）
- 週次タスク用の比較基準とドラフト PR の生成計画（[実行方法](weekly-research.md#週次実行とドラフト-pr)）

## Phase 3・4　検索・公開・接続の検証記録

| 到達点 | 記録 |
|---|---|
| CLIとWebで能力および手段を検索し、根拠水準で絞り込む | [検索仕様と公開手順](capability-search.md) |
| 2026年12月12日に新規接続と既存接続の応答を比較 | [Codex接続確認](codex-qualification-2026-12-12.md) |
| 一般能力166件の詳細定義と関連229件を収録 | [Phase 4.3f](phase4-3f-index.md) · [3b09117](https://github.com/ludi-uni/ai-capability-map/commit/3b09117db2c4d7ac42dbc2fe5b2e6e3f78df19d5) |
| 第3回の対応付け後にカタログ、Web版、MCPを検査 | [カタログ検証](https://github.com/ludi-uni/ai-capability-map/actions/runs/48935168154) · [Web版の公開](https://github.com/ludi-uni/ai-capability-map/actions/runs/48935168028) · [MCP通信試験](https://github.com/ludi-uni/ai-capability-map/actions/runs/48935168188) |
