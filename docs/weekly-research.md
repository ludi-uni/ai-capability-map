# Phase 2 — 週次調査の取得と差分

前回の [Tier 1 調査](phase1-tier1-audit.md) と同じ5リポジトリ・4配布パッケージを [対象一覧](../research/weekly-targets.json) に固定している。リポジトリの公開リリースと公開アドバイザリ、指定版のレジストリ情報、OSV と GitHub reviewed の照会を記録する。PyPI/npm の照会は配布候補の対応表を使用する。Qdrant サーバー側はリポジトリの公開情報が対象。

```sh
python scripts/weekly_research.py > first.json
python scripts/weekly_research.py --baseline first.json > next.json
```

出力は JSON。スナップショット、更新候補の Markdown、投稿計画の JSON は、ファイルにリダイレクトした際に UTF-8 で読み戻せる。初回は `baseline_used` が false。次回は同じ項目の値を比較して `changes` を出す。公開アドバイザリは ID、更新日時、撤回日時を記録する。配布パッケージではレジストリが報告した配布物のハッシュと yanked・deprecated の状態も比較する。取得時刻の変化だけで差分は出ない。

異常やページ取得の中断があれば、取得済みの観測値を出力し、`unavailable` に対象を記録して終了コード 1 を返す。未完了の項目は差分から除外する。再実行では直近の完全な出力を基準にする。`no_longer_tracked` は対象一覧から項目が外れたことを示す。

リポジトリの出典は GitHub の [最新リリース API](https://docs.github.com/en/rest/releases/releases#get-the-latest-release) と [公開アドバイザリ API](https://docs.github.com/en/rest/security-advisories/repository-advisories#list-repository-security-advisories-for-a-repository)。新しいリリースを観測しても照会対象の配布版は固定したままなので、版の対応はレビュー時に確認する。コンテナの digest、ライセンス条件、上流と集約元の記載差は引き続き [Tier 1 の手動確認](phase1-tier1-audit.md#週次再調査の手順) の対象。

## 更新候補を生成する

```sh
python scripts/weekly_update_candidates.py first.json next.json > review.md
```

2つのスナップショットから差分を再計算し、確認先と変更された値を Markdown で出力する。アドバイザリは変化した ID のみ表示する。公開一覧から消えた項目は観測差として扱い、撤回や修正の判断は出典で行う。

今回の取得に未確認項目がある場合は、確認できた更新候補と未確認項目をそれぞれ出力して終了コード 1 を返す。基準側には完全なスナップショットを使う。

比較する両方のスナップショットで、`schema_version` には整数の `1` を使う。`true` を版番号に使った入力や、`complete: true` と同時に `error` にエラー内容が残る入力は、更新候補や投稿計画を生成する前に拒否する。

## 週次実行とドラフト PR

`main` の[比較基準](../research/weekly-baseline.json)を使い、次の2つのコマンドで調査と投稿計画の生成を行う。リポジトリ内のCLIは計画のJSONを出力するところまでを担当する。定期起動とGitHubへの投稿は別の工程である。

```sh
python scripts/weekly_research.py --baseline research/weekly-baseline.json > current.json
python scripts/weekly_review_plan.py research/weekly-baseline.json current.json
```

| 計画の状態 | 判定 | 次の作業 |
|---|---|---|
| `incomplete` | 取得できなかった対象がある。終了コードは1。 | 比較基準を維持し、`unavailable` の内容を確認して再調査する。 |
| `unchanged` | すべて取得でき、観測値に差がない。 | 比較基準を維持する。 |
| `ready` | すべて取得でき、観測値に差がある。 | 提案されたブランチ名、変更内容、根拠と確認先をレビューする。 |

ドラフトPRを作る場合は `ready` の計画を使い、GitHubで比較基準ファイルだけを変更する。同じ観測差には同じブランチ名が付くため、既存のドラフトがあれば維持する。人がPRを確認してマージすると次回の比較基準が更新される。カタログの評価や根拠を変更する場合は[調査手順](catalog-research-protocol.md)に沿って別途確認する。
