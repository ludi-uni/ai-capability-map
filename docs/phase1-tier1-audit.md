# Phase 1.1 — Tier 1 の調査試行

2026-12-02 JST。3件の既存 Enabler を対象に、公開版、上流ライセンス、リリースの観測日、公開アドバイザリを確認した。Docling を配布メタパッケージと実装パッケージに、Qdrant をサーバーと2つの SDK に分けた。以下の確認は公開資料と API に基づく E1。対象ソフトウェアの実行と、依存関係・モデル・コンテナ OS の監査は未実施。

## 対象と保守情報

| 対象 | 固定した配布版・経路 | 公開日 UTC と上流情報 | 確認した本体ライセンス |
|---|---|---|---|
| Docling | PyPI [`docling`](https://pypi.org/project/docling/2.155.0/) と [`docling-slim`](https://pypi.org/project/docling-slim/2.155.0/) 2.155.0。固定版の [配布定義](https://github.com/docling-project/docling/blob/4335cd36b13d927a3d3bc71d6b08e351251e6ff4/packages/docling/pyproject.toml) で `docling-slim[standard]==2.155.0` を確認 | 2026-11-30 [v2.155.0](https://github.com/docling-project/docling/releases/tag/v2.155.0) | [MIT](https://github.com/docling-project/docling/blob/4335cd36b13d927a3d3bc71d6b08e351251e6ff4/LICENSE)。モデルの条件は個別確認が必要 |
| Pandoc | [Hackage の `pandoc` 3.14](https://hackage.haskell.org/package/pandoc-3.14) と上流リリースの公開メタデータ | 2026-11-12 [3.14](https://github.com/jgm/pandoc/releases/tag/3.14)。[変更履歴](https://pandoc.org/releases.html) の 2026-11-10 は別の記載日 | [Cabal 定義](https://github.com/jgm/pandoc/blob/3dde36a9ddd68b8677397d9c59c891d9b8763b89/pandoc.cabal) と [COPYRIGHT](https://github.com/jgm/pandoc/blob/3dde36a9ddd68b8677397d9c59c891d9b8763b89/COPYRIGHT) で GPL-2.0-or-later。個別の例外あり |
| Qdrant サーバー | Docker Hub [`qdrant/qdrant:v1.20.3` のタグ情報](https://hub.docker.com/v2/namespaces/qdrant/repositories/qdrant/tags/v1.20.3)。レジストリ報告の digest は `sha256:688a2aad51c5d5321b475f797ba54d706c712988b80a20d4a56bc70b321f3649` | 2026-12-01 [v1.20.3](https://github.com/qdrant/qdrant/releases/tag/v1.20.3) | [Apache-2.0](https://github.com/qdrant/qdrant/blob/0e7061a7ad2e0660ca7507ad154eb2e95e6f51c6/LICENSE) |
| Qdrant Python SDK | PyPI [`qdrant-client` 1.20.0](https://pypi.org/project/qdrant-client/1.20.0/) | 2026-10-22 [v1.20.0](https://github.com/qdrant/qdrant-client/releases/tag/v1.20.0) | [Apache-2.0](https://github.com/qdrant/qdrant-client/blob/bfb4438d1a4ff5a4fd4a1d9e4f4fe81b46d170d3/LICENSE) |
| Qdrant JS REST SDK | npm [`@qdrant/js-client-rest` 1.20.0](https://registry.npmjs.org/@qdrant%2fjs-client-rest/1.20.0) | 2026-10-22 [v1.20.0](https://github.com/qdrant/qdrant-js/releases/tag/v1.20.0) | [Apache-2.0](https://github.com/qdrant/qdrant-js/blob/2a3b4bcdb642c233a4f72acfd8c6920d26eca068/LICENSE) |

公開日は GitHub Release の `published_at`。観測時には5つのリポジトリで調査対象が最新安定リリースとして返った。保守期限とサポート水準は未確認。Docling と両 Qdrant SDK の配布物の確認範囲は [既存の配布元調査](package-publisher-evidence.md) に記録している。

Pandoc のテンプレートは上流文書で GPL v2 以降または BSD 3-Clause と記載されている。機能評価に追加した O05 は本体ソースの宣言を対象とする。利用する配布物に含まれる依存物やテンプレートの条件は、配布物ごとに確認する。

## 公開アドバイザリで確認した範囲

| 対象 | 照会方法と結果 | 残る確認 |
|---|---|---|
| Docling と Docling Slim 2.155.0 | PyPI で両版を確認。OSV と GitHub の reviewed 照会は両方とも完了し、両パッケージで対象版への一致は0件。上流リポジトリの公開一覧も確認 | 上流と集約元の範囲表記に下記の差あり。実環境の依存・機能オプションは未調査 |
| Pandoc 3.14 | [上流の1件](https://github.com/jgm/pandoc/security/advisories/GHSA-xj5q-fv23-575g) と [Haskell Security Advisory Database の Pandoc 項目](https://haskell.github.io/security-advisories/) を確認。上流の影響範囲は 1.13～3.1.3 で、調査版は範囲外 | 既存の一括照会ツールの対象外。Haskell 依存物と配布バイナリの構成は未調査 |
| Qdrant サーバー v1.20.3 | [上流公開一覧](https://github.com/qdrant/qdrant/security/advisories) の3件を確認。Docker イメージ・バイナリを対象とする2件では調査版は記載範囲外。残る1件は Rust パッケージとして記載 | コンテナイメージとバイナリのアドバイザリ照合は上流公開一覧の範囲。イメージ内の依存物・導入設定は未調査 |
| Qdrant Python SDK 1.20.0 | PyPI 版を確認。OSV と GitHub reviewed の両方が完了し、一致は0件。[SDK 上流の1件](https://github.com/qdrant/qdrant-client/security/advisories/GHSA-j54v-v953-65v2) で 1.20.0 は修正版と記載 | SDK の依存物は未調査 |
| Qdrant JS REST SDK 1.20.0 | npm 版を確認。OSV と GitHub reviewed の両方が完了し、一致は0件。[JS SDK 上流公開一覧](https://github.com/qdrant/qdrant-js/security/advisories) は0件 | SDK の依存物は未調査 |

Docling の [上流 GHSA-4xhp-xg4w-8ppm](https://github.com/docling-project/docling/security/advisories/GHSA-4xhp-xg4w-8ppm) は影響範囲に下限だけを示し、同じページの修正版欄に 2.120.3 を記載している。[GitHub reviewed の API](https://api.github.com/advisories/GHSA-4xhp-xg4w-8ppm) と [OSV の個別レコード](https://api.osv.dev/v1/vulns/GHSA-4xhp-xg4w-8ppm) は 2.120.3 を境界としている。集約元の照会結果を記録し、上流の範囲表記差は未解決の観測事項として次回も確認する。

## 週次再調査の手順

1. リポジトリ5件の `releases/latest` を比較し、予定対象版が変わったら新しい版を別の行にする。公開日とバージョンを記録する。
2. 固定版のライセンス原文と配布名を確認する。サーバー、SDK、メタパッケージで対象を分ける。
3. リポジトリの `security-advisories?per_page=100` を確認する。次ページがある場合は最終ページまで確認し、途中で失敗した場合は未完了と記録する。PyPI/npm は登録済み対応の `scripts/package_audit.py --github-advisories --target` を使う。Docling Slim は固定版の配布定義で対応を確認してから、`package_identity.py`、`osv_lookup.py`、`github_advisories.py` を同じ版に対して個別に使う。
4. 前回との差分に加え、対象版、照会の状態、出典間の食い違い、取得範囲を残す。検索で0件だった場合も、結果の範囲は照会した情報源の対象に限る。

同日に手動で再確認した。5リポジトリの公開タグと上流アドバイザリ件数は初回の観測と一致した。12:44 JST の再照会では、4つの PyPI/npm 対象でレジストリ照会が成功し、OSV・GitHub reviewed の結果も初回と同じだった。次回確認時は、Docling の範囲表記差と Qdrant サーバーのイメージ digest を比較に含める。
