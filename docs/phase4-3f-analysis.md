# Phase 4.3f — 何を観測し、どう分析し、どこまで確認したか

架空の画面表示試験で、表示までの時間を50回記録するのが性能測定である。測定できなかった5回を明記し、事前の基準に沿って判定できる範囲を示すのが性能評価になる。集計と表示の境界で単位が秒からミリ秒へ正しく変わるかを確かめる課題は統合試験に当たる。

調査の起点は `4696ab12c636f4caee52a7e673b035e0d4174f34`。参照日は全件2026-12-12（JST）。以下は定義の根拠と、登録した関連の向き・代替経路を示す。資料を参照しただけで実装の動作や対応範囲を認定していない。

## C11 観測・測定

| 能力 | 一次資料・参照箇所と採用した判断 | 関連先と使い分け |
|---|---|---|
| [C11.event-detection](../data/capabilities/C11.event-detection.json) イベント検出 | Prometheus [Alerting rules](https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/)（閲覧時のlatest、節内に版番号なし）式と継続時間を扱う `for` の説明。瞬間的な変化と継続条件を分けた。 | `C11.system-state-observation` の観測値や、受け取った記録の列から事象を検出できる。 |
| [C11.performance-measurement](../data/capabilities/C11.performance-measurement.json) 性能測定 | W3C [Performance Timeline](https://www.w3.org/TR/2013/REC-performance-timeline-20131212/)（2013-12-12勧告）§4.2 PerformanceEntry（旧版）。[後続の草案](https://www.w3.org/TR/performance-timeline/)（2025-05-21 Candidate Recommendation Draft）は初版を置き換える旨を記載。計測の起点と区間を記録する例。ブラウザ以外への適用条件は個別に定める。 | `C13.test-design` で負荷や区間を決められる。用意済みの試験条件で計測だけを行う場合もある。 |
| [C11.physical-measurement](../data/capabilities/C11.physical-measurement.json) 物理量測定 | JCGM 国際計量用語集 VIM 第3版 [2.1 Measurement](https://jcgm.bipm.org/vim/en/2.1.html)、[2.9 Measurement result](https://jcgm.bipm.org/vim/en/2.9.html) 注2。量の値とその不確かさを分けて扱う。 | `C12.data-quality-check` で測定記録を点検できる。測定者が基準と見本を直接比較して値を記録することもできる。 |
| [C11.speech-recognition](../data/capabilities/C11.speech-recognition.json) 音声認識 | [Web Speech API](https://webaudio.github.io/web-speech-api/)（2026-10-27 Draft Community Group Report）§4.1.6–4.1.8。認識不能、候補、確定状態の区別を採用。実装間の精度は扱わない。 | `C01.information-extraction` で発話から項目を取り出す前に、書き起こしだけを返せる。 |

## C12 データ処理・分析

| 能力 | 一次資料・参照箇所と採用した判断 | 関連先と使い分け |
|---|---|---|
| [C12.data-preprocessing](../data/capabilities/C12.data-preprocessing.json) データ前処理 | scikit-learn 1.10.0 [Preprocessing data](https://scikit-learn.org/stable/modules/preprocessing.html) §8.3.1。基準となるデータと変換を適用するデータを分ける。尺度変更は前処理の一例。 | `C12.data-quality-check` で欠測を把握できる。整合性確認済みのデータにも尺度変更を適用できる。 |
| [C12.exploratory-analysis](../data/capabilities/C12.exploratory-analysis.json) 探索的分析 | NIST/SEMATECH e-Handbook [§1.1.1 What is EDA?](https://www.itl.nist.gov/div898/handbook/eda/section1/eda11.htm)（オンライン版、節内に版番号なし）。構造や外れ値の探索を、あらかじめ定めた仮説の判定と区別した。 | `C04.hypothesis-formation` で特徴から説明を考えられる。特徴の記録だけで終える場合もある。 |
| [C12.numerical-computation](../data/capabilities/C12.numerical-computation.json) 数値計算 | SciPy 1.18.0 [brentq](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.brentq.html) Parameters・Returns。許容誤差、反復の上限、収束情報を扱う例。数値計算全般を求根法に限定しない。 | `C13.reproducibility` で過去の結果を再検査できる。初めて求める近似値では元の式や参照解で確認できる。 |
| [C12.prediction-causal-analysis](../data/capabilities/C12.prediction-causal-analysis.json) 予測・原因分析 | scikit-learn 1.10.0 [Failure of Machine Learning to infer causal effects](https://scikit-learn.org/stable/auto_examples/inspection/plot_causal_interpretation.html) 欠落変数による偏りの例と結論。予測と要因の効果の推定は個別に検査する。 | `C12.statistical-analysis` で推定の幅を調べる場合と、提供済みの予測モデルを新しい入力に適用するだけの場合がある。 |
| [C12.visualization](../data/capabilities/C12.visualization.json) データ可視化 | Vega-Lite [Encoding](https://vega.github.io/vega-lite/docs/encoding.html)（閲覧時のVega-Liteは6.5.0）「Encoding Channels」、W3C WAI [Complex Images](https://www.w3.org/WAI/tutorials/images/complex/) 図表の説明例（2026-04-08更新）。値と視覚表現の対応と、図以外の読み取り手段を扱う。 | `C12.exploratory-analysis` に図を使える。既知の集計結果を伝えるだけの図も作れる。 |

## C13 検証・品質保証

| 能力 | 一次資料・参照箇所と採用した判断 | 関連先と使い分け |
|---|---|---|
| [C13.formal-verification](../data/capabilities/C13.formal-verification.json) 形式検証 | [Dafny Reference Manual 4.9.1](https://dafny.org/v4.9.1/DafnyRef/DafnyRef) §7.1.1–7.1.2。前提と事後条件を明示する検証の例。記述した性質と利用者の意図が一致するかは別に調べる。 | `C03.requirements-structuring` の結果から性質を定める場合も、既に論理式で与えられた性質を調べる場合もある。 |
| [C13.integration-testing](../data/capabilities/C13.integration-testing.json) 統合試験 | ISTQB [CTFL Syllabus v4.0.1](https://istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf#page=29) §2.2.1。構成要素間と外部システムとの相互作用を、単体の挙動と区別した。 | `C20.interface-conformance` で仕様との差を調べるほか、接続した全体の最終状態だけを観測することもできる。 |
| [C13.performance-evaluation](../data/capabilities/C13.performance-evaluation.json) 性能評価 | AWS [PERF01-BP06](https://docs.aws.amazon.com/wellarchitected/latest/performance-efficiency-pillar/perf_architecture_use_benchmarking.html)（オンライン版、版番号なし）Implementation guidance。基準、代表的な負荷、指標を先に決めて比較する。 | `C11.performance-measurement` の結果を用いる。第三者から条件付きの測定記録を受け取れば、評価する人が再計測する必要はない。 |

今回の各組み合わせでは代替経路があるため、無条件の前提は登録しなかった。測定の許容差、試行回数、判断を保留する条件は、対象や用途に合わせて実施前に決める。
