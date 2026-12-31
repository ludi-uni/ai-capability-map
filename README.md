# AI Capability Map

AIに任せたい仕事から必要な能力を探し、使えそうなツールやサービス、手順書、仕様書と、その根拠を確認できるカタログです。

能力は特定のモデルや方法論から独立して定義します。たとえば「画像から文字を読み取る」という能力に対し、どの手段をどんな条件で使えるかを個別に記録します。将来は、利用環境ごとに不足する能力を調べ、補う手段を探せるようにする計画です。

A capability-first catalog of tools, knowledge, procedures and execution environments for AI agents.

**[Web版で能力を探す](https://ludi-uni.github.io/ai-capability-map/#view=capabilities)** · [現在の計画と進捗](ROADMAP.md) · [文書案内](docs/README.md)

## いま使えるもの

一般能力167件に、説明・入出力・検証条件・リスクと、対応手段を記録しました。手段は重複を除いて132件です。Web版、オフラインHTML、CLI、読み取り専用のローカルMCPから同じカタログを検索できます。

**評価171件のうち、実行確認（E3）以上が94件、ソース・実装情報の確認（E2）が3件、公式資料の確認（E1）が74件です**（2026-12-30〜31にCapability Scoutで検証した結果を反映）。成功条件との照合（E4）まで記録しているのはOpenLive2D-Lite SDK、@pixiv/three-vrm、Ajian Motionの3件で、E3の評価は実行記録を根拠に残しつつ outcome は not_tested のままです。たとえば[タスク分解](https://ludi-uni.github.io/ai-capability-map/#view=capabilities&id=C06.task-decomposition)にはNASAの手順書を登録しています。作業範囲を分解する方法を参照できますが、担当者を自動で割り当てる機能は確認していません。

| 知りたいこと | 読む場所 |
|---|---|
| どの能力が必要か | [一般能力一覧](docs/general-capabilities.md)と、Web版の「能力の詳細」。入力・出力と関連する能力をたどれます。 |
| 手段ごとに何を確認したか | [対応例と根拠](docs/phase1-batch-03.md)と、Web版の「評価の詳細」。確認条件や出典を読めます。 |
| 根拠の強さや試験結果をどう読むか | [評価基準](docs/capability-assessment.md)。証拠の水準と動作試験の結果を別々に記録します。 |
| これから何を確認するか | [ロードマップ](ROADMAP.md)。進捗、未確認事項、次の作業の完了条件をまとめています。 |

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

最初の検索では、意味検索（`C02.semantic-search`）に対応するQdrantの記録が見つかります。`support: E3` は実行して機能を確認したこと、`outcome: not_tested` は成功条件との照合結果が未記録であることを示します。

`type` は手段の種類です。Tesseract OCR は実行、NASAの作業分解ハンドブックは手順、Gherkinのシナリオ記述ガイドは知識に分類しています。`--min-support E2` を指定すると、資料確認までの候補は除外されます。HTML版は生成した `dist/index.html` をブラウザで開いてください。

[検索条件・Web版・MCPの使い方](docs/capability-search.md) · [Codex接続の確認手順](docs/codex-qualification.md)

MCPは起動時にデータを読み込みます。更新後に古い結果が出る場合は、利用中の接続を再起動し、`WBS NASA` などの検索結果を同じ版のCLIと照合してください。

## データの更新と検証

- [能力定義の記述方法](docs/capability-enrichment-guidelines.md) · [対応手段の調査手順](docs/catalog-research-protocol.md) · [週次調査と差分](docs/weekly-research.md)
- [データモデル](docs/data-model.md) · [JSON Schema](schemas/) · [能力](data/capabilities/) · [専門分野](data/domains/) · [手段](data/enablers/) · [評価](data/assessments/) · [根拠](data/evidence/) · [出典](data/sources/)

開発用のPython 3.12環境で、リポジトリのルートから実行します。

```sh
python -m pip install -r requirements-dev.txt
python scripts/validate.py
python scripts/catalog_coverage.py
python -m unittest discover -s tests
```

検証ではデータの形式、参照関係、根拠と評価の整合性を確認します。登録した候補はインストールも実行もしません。個々の主張の正確さ、利用条件、安全性は別途確認が必要です。

## 公開とライセンス

[Web版](https://ludi-uni.github.io/ai-capability-map/)はカタログの更新に合わせて公開します。[GitHub Releases](https://github.com/ludi-uni/ai-capability-map/releases)では版を指定して配布します。[v0.1.0](https://github.com/ludi-uni/ai-capability-map/releases/tag/v0.1.0) はPhase 0のプレリリースです。[リリース手順](docs/release-process.md)に両者の違いを記載しています。

このプロジェクトの独自成果物には [Apache-2.0](LICENSE) を適用します。第三者の資料や登録ツールにはそれぞれの条件が適用されます。[ライセンス方針](docs/licensing-policy.md)を参照してください。
