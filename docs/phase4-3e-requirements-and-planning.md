# Phase 4.3e — 依頼を整理して、実行できる計画を作る

[一般能力一覧](general-capabilities.md)で重要度が5段階中5とされている領域のうち、詳細定義がなかった「課題・要求分析」6件と「計画・スケジューリング」7件を調査した。起点は `e9c805282c0477774844f507f5ded4ad7db58834`。既存のID、分類、名称と草案の状態を維持した。

## 一つの依頼を13の観点で読む

以下の依頼と数値は分類のための架空の例である。

> 毎週月曜の9時までに、担当者が前週の受付件数を今の共有先で確認できるようにしたい。原本は変えないでほしい。できればグラフも付けたい。

### 確かめたいことを整理する

| 能力 | この例で残すもの |
|---|---|
| [課題発見](../data/capabilities/C03.problem-discovery.json) | 「誰が、いつ、何を確認できずに困るか」を記述する。過去の遅延の有無や原因は依頼文だけでは分からない。 |
| [要求抽出](../data/capabilities/C03.requirements-extraction.json) | R1 前週分の受付件数を確認できる、R2 月曜9時までに既存の共有先で見られる、R3 原本を変更しない。グラフは希望として別に残す。 |
| [制約整理](../data/capabilities/C03.constraints-analysis.json) | 期限、共有先、原本の保持を計画に反映する。前週の境界、集計の単位、入力が届かない場合の扱いは確認事項とする。 |
| [要求構造化](../data/capabilities/C03.requirements-structuring.json) | 「担当者が確認できる」を親にして、集計内容と閲覧条件を分ける。原本保持はどちらにもかかる横断条件として一度だけ記録する。 |
| [成功条件定義](../data/capabilities/C03.success-criteria.json) | 集計単位が確定し正解が5件の試験データなら、9時までに担当者が共有先で5件と読め、原本が変わっていないことを確かめる。入力未着は0件の根拠にならない。 |
| [要求追跡](../data/capabilities/C03.requirements-tracing.json) | R1と集計表の件数欄・正解値の照合、R2と掲載先・閲覧時刻、R3と原本の前後比較を結び付ける。期限が変われば、R2から影響する検査と工程を逆引きできる。 |

### 日程に落とし、ずれが生じたら見直す

例の続きとして、入力は月曜6時30分にそろい、担当者は1人で、以下の作業は直列に進めると仮定する。これらは見積もりの前提であり、依頼者が指定した条件には加えない。

| 能力 | この例で残すもの |
|---|---|
| [プロセス選択](../data/capabilities/C06.process-selection.json) | 集計単位が曖昧な初回は見本で合意を取り、合意後の定例作業はチェックリストで進める。集計規則が変わったら再確認する。 |
| [タスク分解](../data/capabilities/C06.task-decomposition.json) | A 入力確認、B 集計、C 照合、D 掲載・閲覧確認に分け、確認済み入力、集計表、照合記録、閲覧記録を各作業の完了の目印にする。 |
| [依存関係分析](../data/capabilities/C06.dependency-analysis.json) | BにはAの確認済み入力、CにはBの集計表、DにはCの照合記録が必要。単に担当者が同じという理由で決まる順番とは区別する。 |
| [工数見積もり](../data/capabilities/C06.effort-estimation.json) | Aが30分、Bが60分、Cが30分、Dが15分なら、1人で合計135分（2.25人時）。入力待ちで手を動かさない時間は別に扱う。 |
| [工程計画](../data/capabilities/C06.scheduling.json) | 6時30分開始で、Aが7時、Bが8時、Cが8時30分、Dが8時45分に終了予定。期限までの余裕は15分。 |
| [進捗追跡](../data/capabilities/C06.progress-tracking.json) | 8時の時点でAが完了、Bは残り30分、CとDは未着手なら、残りは75分。同じ条件での完了見込みは9時15分となり、当初計画から30分、期限から15分遅れる。 |
| [再計画](../data/capabilities/C06.replanning.json) | 直列条件と残りの所要時間を維持したままでは9時に間に合わない。期限の調整案と影響を示す。照合の省略や基準計画の書き換えで遅れを隠さず、確定した実績を保持する。 |

## 関係を登録した理由

各行の登録元から右列の能力へ直接の関連を登録した。作業の流れには引き渡し条件があるが、必要な情報がすでに渡されている場合もある。そのため、この例の実行順序をカタログ全体の前提にせず、調べた13件の `requires_ids` は空配列にした。逆向きの参照は `related_from` を使う。

| 登録元 | 関連先を使う場面と代替経路 |
|---|---|
| `C03.problem-discovery` | `C03.requirements-extraction` に未充足のニーズを渡したり、`C04.hypothesis-formation` で原因の候補を考えたりできる。影響を受ける人と望ましい状態の差を特定した時点で完了する依頼もある。 |
| `C03.requirements-extraction` | `C01.information-extraction` で拾った記述を使うほか、本人から直接聞いた要望も扱える。`C03.requirements-structuring` は複数の要求を整理するときに役立つが、一つの発言から要求を特定するだけの作業もある。 |
| `C03.constraints-analysis` | `C03.requirements-structuring` で横断条件を関連付け、`C06.scheduling` に期限や利用可能時間を渡せる。制約の一覧と矛盾点だけを先に示すこともできる。 |
| `C03.requirements-structuring` | `C03.requirements-tracing` で上位要求との対応を維持し、`C06.task-decomposition` で実施作業に分けられる。初期の要求整理では、履歴管理や作業の割り当てを始める前に要求間の関係だけを示せる。 |
| `C03.success-criteria` | `C13.test-design` で判定基準を扱うケースを作り、`C13.validation` で利用目的を満たすかを調べられる。基準の合意は、試験を設計・実施する前にも成立する。 |
| `C03.requirements-tracing` | `C19.change-tracking` の記録を使って変更の影響を調べたり、`C03.success-criteria` の判定基準に対応付けたりする。要求と出典だけの対応表からも追跡を始められる。 |
| `C06.task-decomposition` | 作業の境界を `C06.dependency-analysis` と `C06.effort-estimation` に渡す。順序や工数を決める前に、分解した作業が全体を覆うか確認できる。 |
| `C06.dependency-analysis` | `C06.scheduling` で順序の制約を日程に反映する。日付が未定でも作業同士の循環や引き渡しの不足は検出できる。パッケージの互換版を選ぶ依存関係解決とは目的が異なる。 |
| `C06.effort-estimation` | `C06.scheduling` に作業量を渡せる。担当者の稼働日が未確定でも、前提を置いて必要な人時を見積もれる。 |
| `C06.scheduling` | `C06.progress-tracking` で計画と実績を比較できる。初回の日程は実績がなくても作れる。 |
| `C06.progress-tracking` | `C11.system-state-observation` の記録や担当者の報告を実績として使える。`C06.replanning` は計画変更が必要な場合の後続作業で、進捗の報告だけなら計画を変える必要はない。 |
| `C06.replanning` | `C06.scheduling` で日程を組み直し、必要に応じて `C17.approval-management` に改訂案を渡せる。日付を変えず手順だけを見直す場合や、承認前の案を比較する場合もある。 |
| `C06.process-selection` | `C03.constraints-analysis` で整理した条件と `C17.risk-management` の評価を判断材料にできる。条件や許容範囲がすでに示されていれば選択だけを行える。 |

## 定義の根拠と適用範囲

2026-12-12（JST）に以下の一次資料を参照した。各組織の個別の手続きは一般の作業には課さない。週次集計の例、カタログ内の分類、関連の方向は今回の編集上の判断である。

- **課題発見**には、英国政府 [User research in discovery](https://www.gov.uk/service-manual/user-research/user-research-in-discovery)（2016-11-18公開）冒頭と「Typical user research activities」から、誰が何を目指し、現在の方法でどこにつまずくかを観察する考え方を採用した。米国 IRS [Document Standards](https://www.irs.gov/irm/part2/irm_02-005-004) §2.5.4.4.1（2024-12-10）の様式例「1.1 Problem Definition」も、現状と望ましい状態の差から問題を記述する根拠にした。
- **NASA Systems Engineering Handbook**（NASA/SP-2016-6105 Rev 2、[原資料](https://science.nasa.gov/wp-content/uploads/2023/04/nasa_systems_engineering_handbook_0.pdf)）。以下の節番号は同書に対応する。リンクした章と付録のWeb版は2023-07-26更新。
  - [§4.1、§4.2、§4.3](https://www.nasa.gov/reference/4-0-system-design-processes/) にある関係者の期待、制約、要求の明確化、論理分解を、要求抽出・制約整理・要求構造化の境界に使った。要求候補の抽出だけでは合意済みの仕様とは扱わない。
  - §4.1.1.2.6 の利用者が期待する効果と [Appendix E](https://www.nasa.gov/reference/system-engineering-handbook-appendix/) の妥当性確認の対応から、成功条件定義では何をもって目的達成とするかを明示した。具体的な試験ケースは試験設計で扱う。
  - [§6.2.1.2.3](https://www.nasa.gov/reference/6-2-requirements-management/) と Appendix D の要求・出典・検証方法の対応を、要求追跡に採用した。関連する記録を両方向にたどれることと、カタログの関連を二重に登録することは別である。
  - §3.11「Tailoring and Customization」から、プロセス選択では規模やリスクに合わせて進め方を調整し、必須条件に影響する変更を識別することを採用した。
- **NASA [Work Breakdown Structure (WBS) Handbook](https://ntrs.nasa.gov/citations/20200000300)**（NASA/SP-3404、2019-11-01、概要）と [PP&C Glossary](https://www.nasa.gov/ocfo/ppc-corner/ppc-glossary/)（2025-02-18更新、「Work Package」「Predecessor」）。タスク分解が表す範囲の階層と、依存関係分析が表す作業の先行条件を分けた。
- **GAO [Schedule Assessment Guide](https://www.gao.gov/products/gao-16-89g)**（GAO-16-89G、2015-12-22、[本文](https://www.gao.gov/assets/gao-16-89g.pdf)）。
  - Best Practice 1・2 の作業範囲と順序を、タスク分解と依存関係分析に反映した。工数見積もりと工程計画では、Best Practice 3 内の小節「Resources, Effort, and Duration」と Best Practice 4 内の小節「Calendars」に基づき、資源・工数・期間を区別した。
  - Best Practice 9・10 の実績による更新と基準計画の維持から、進捗追跡と再計画の違いを整理した。進捗を把握しただけで計画変更が承認されたとはみなさない。

## 検索して確認する

```sh
python scripts/search.py "要件定義"
python scripts/search.py "受け入れ基準"
python scripts/search.py "WBS"
python scripts/search.py "ガントチャート"
```

「要件定義」では要求抽出と要求構造化の両方を候補にする。「受け入れ基準」は成功条件定義、「WBS」はタスク分解、「ガントチャート」は工程計画を探す手掛かりになる。検索語が一致しても、図の描画やツールの利用が実証されたことにはならない。

今回の13件には評価を追加していない。工数の推定精度、実際の並行可能性、業務ごとの承認条件は、対象の実績や制約と照らして別途確かめる必要がある。

## 検証記録

2026-12-12（JST）、作成担当とは別のAIエージェントが、13件の分類と関連、資料の適用範囲、例の計算、検索語を照合した。指摘を受けて、課題発見の根拠として現状の観察と目標との差を扱う一次資料を補い、GAOの小節の表記を修正した。

| ローカル検査 | 結果 |
|---|---|
| `python scripts/validate.py`、`python -m unittest discover -s tests` | カタログ検証と135テストが合格。追加した関連23件を含む全112件の関連先に詳細があり、逆向き重複は0件。 |
| `python scripts/search.py` | 13件をIDと日本語名で計26回照合。新しい検索語8例でも該当する能力を取得し、評価が必要な条件で除外されることを確認。 |
| `python tests/mcp_smoke.py`、`python tests/codex_smoke.py` | SDK経由と新規Codex接続の両方が合格。別途、新規に起動したMCPで検索語8例、全189能力の詳細と関係、16手段の逆引きを確認。既存接続の状態は[別の検証記録](codex-qualification-2026-12-12.md)に記載。 |
| `python scripts/check_site_js.py`、[ブラウザ回帰試験](capability-search.md) | 1280×900ライト表示と375×812ダーク表示で検索例と全関連のリンクを両方向から照合。 |
