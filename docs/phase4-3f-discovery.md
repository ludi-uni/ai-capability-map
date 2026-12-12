# Phase 4.3f — 情報を探し、案を作り、判断するまで

架空の図書館で予約の待ち時間を減らす場合、待ち順の決め方を幅広く発想し、既存の窓口を残す案と受け渡し場所を増やす案に具体化し、限られた時間と人員で成立するかを比較する。それぞれの成果物はアイデアの集合、比較できる代替案、実現性の判断で異なる。

NASAの節番号は [Systems Engineering Handbook Rev 2](https://science.nasa.gov/wp-content/uploads/2023/04/nasa_systems_engineering_handbook_0.pdf) に対応する。英国財務省の Green Book は[2026年版](https://www.gov.uk/government/publications/the-green-book--2/the-green-book-2026)（2026-10-28更新）を参照した。

調査の起点は `4696ab12c636f4caee52a7e673b035e0d4174f34`。参照日は全件2026-12-12（JST）。以下は定義の根拠と、登録した関連の向き・代替経路を示す。資料を参照しただけで実装の動作や対応範囲を認定していない。

## C01 情報探索・調査

| 能力 | 一次資料・参照箇所と採用した判断 | 関連先と使い分け |
|---|---|---|
| [C01.literature-search](../data/capabilities/C01.literature-search.json) 文献・論文探索 | Cochrane Handbook v6.5.1 [第4章](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-04)（2025年3月更新）§4.4。問いに沿った検索概念と異表記の組み合わせを採用し、分野固有の採否基準は一般化しない。 | `C01.source-evaluation` に候補を渡せる。まず書誌一覧だけを作る場合は評価を後に回せる。 |
| [C01.market-research](../data/capabilities/C01.market-research.json) 市場・競合調査 | 米国SBA [Plan your business](https://www.sba.gov/counseling/plan-your-business/)「Market research and competitive analysis」（オンライン版、版番号なし）。需要・市場規模と競合の特徴を分けて調べる。 | 複数の調査を `C01.evidence-synthesis` でまとめる方法と、時点を固定した単一の統計表を比較する方法がある。 |
| [C01.patent-search](../data/capabilities/C01.patent-search.json) 特許探索 | WIPO [The PATENTSCOPE User’s Guide](https://www.wipo.int/documents/d/patentscope/docs-en-patentscope_user_guide.pdf)（2020年5月更新）「Search Interfaces」「Families in PATENTSCOPE」。番号・分類等を使った探索と関連文献の整理を扱う。 | `C02.information-classification` で技術分野を切り分けられる。既知の番号で直接探す場合に新たな分類は要らない。 |

## C02 知識・記憶管理

| 能力 | 一次資料・参照箇所と採用した判断 | 関連先と使い分け |
|---|---|---|
| [C02.information-classification](../data/capabilities/C02.information-classification.json) 情報分類 | W3C [SKOS Reference](https://www.w3.org/TR/2009/REC-skos-reference-20090818/)（2009-08-18勧告）§4–5。分類体系と語のラベルを区別する。[SKOS Primer §3.3](https://www.w3.org/TR/2009/NOTE-skos-primer-20090818/#secdocument)（2009-08-18 Note）では資料を主題概念に結び付けるために別の語彙も利用する。分類理由の記録と判定保留はこのカタログで定めた条件。 | `C02.indexing` で付与結果を検索対象にできる。一つの資料にラベルを付けるだけでも完了する。 |
| [C02.knowledge-relations](../data/capabilities/C02.knowledge-relations.json) 知識関係管理 | W3C [SKOS Reference](https://www.w3.org/TR/2009/REC-skos-reference-20090818/#semantic-relations)（2009年勧告）§8。階層と連想、直接と間接の関係を区別する。 | `C02.information-classification` に利用する概念体系を整備する場面も、二つの既知の概念の関係だけを直す場面もある。 |
| [C02.long-term-memory](../data/capabilities/C02.long-term-memory.json) 長期記憶管理 | Wu ほか [LongMemEval](https://arxiv.org/abs/2410.10813v2)（2025-03-04、v2）Abstract。対話間の情報、時点、訂正と回答保留を検証対象にした。保持許可、利用者間の分離、利用期限は本カタログで加えた条件で、同論文の評価項目には含めていない。 | `C02.context-assembly` で過去の決定を次の作業に渡せる。保存済み情報の訂正だけなら文脈の再構成は不要。 |

## C04 創造・企画

| 能力 | 一次資料・参照箇所と採用した判断 | 関連先と使い分け |
|---|---|---|
| [C04.alternative-generation](../data/capabilities/C04.alternative-generation.json) 代替案生成 | NASA [§6.8.1.2.2](https://www.nasa.gov/reference/6-8-decision-analysis/)。判断に必要な観点から異なる候補を特定し、除外理由も残す。 | `C05.feasibility-assessment` で各案の成立条件を調べる前に、候補の違いだけを明確にできる。 |
| [C04.concept-formation](../data/capabilities/C04.concept-formation.json) 概念形成 | Rosch・Mervis [Family Resemblances](https://matt.colorado.edu/teaching/categories/rm75.pdf)（1975年、原著冒頭・実験5–6）。共通属性と他の区分との重なりから典型例と境界を考える。一つの概念形成理論に限定しない。 | `C04.ideation` で得た案をまとめるほか、既存事例だけを比較して概念を作れる。 |
| [C04.concept-planning](../data/capabilities/C04.concept-planning.json) 企画構造化 | 英国財務省 [Green Book 2026](https://www.gov.uk/government/publications/the-green-book--2/the-green-book-2026) 第4章「Theory of change」。投入、直接の産出、目指す変化のつながりと仮定を記す。 | `C06.task-decomposition` で実施単位に展開できる。企画の目的と構成を決める段階では工程の詳細化を要しない。 |
| [C04.cross-domain-combination](../data/capabilities/C04.cross-domain-combination.json) 異分野知識の組み合わせ | Gentner [Structure-Mapping](https://chunk.cc.gatech.edu/AY2013/cs7601_spring/papers/Gentner.pdf)（1983年、pp.155–170、冒頭）。要素の表面的な類似と関係の対応を区別する。 | `C04.concept-formation` で抽象化した仕組みのほか、与えられた二つの具体例から直接対応を考えられる。 |
| [C04.ideation](../data/capabilities/C04.ideation.json) アイデア生成 | OECD [PISA 2022 Assessment and Analytical Framework](https://www.oecd.org/en/publications/pisa-2022-assessment-and-analytical-framework_dfe0bf9c-en/full-report/component-5.html)（2023年）第4章「Generate diverse ideas」。切り口の多様性と関連性を取り入れた。学習者の尺度をAIの得点へ換算しない。 | `C04.alternative-generation` で実行方法の候補に育てられる。発想を広げる段階では同じ条件で比較できる案に絞る必要はない。 |
| [C04.value-proposition](../data/capabilities/C04.value-proposition.json) 価値提案 | Strategyzer [The Value Proposition Canvas](https://www.strategyzer.com/library/the-value-proposition-canvas)（Web版、版番号なし）冒頭。対象者の目的、障壁、期待する結果と提供内容を結ぶ。 | `C03.problem-discovery` の結果を使う方法と、顧客がすでに示した困り事に対して便益を提案する方法がある。 |

## C05 意思決定支援

日本語の「費用対効果評価」を上位の概念として扱う。[既存IDの方針](catalog-id-policy.md)に従い、英語の識別子は維持した。費用と便益を金額で比較する費用便益分析（CBA）と、費用を金額、成果を件数などの共通単位で扱う費用効果分析（CEA）は、どちらを用いたかが分かるように記録する。

| 能力 | 一次資料・参照箇所と採用した判断 | 関連先と使い分け |
|---|---|---|
| [C05.cost-benefit-analysis](../data/capabilities/C05.cost-benefit-analysis.json) 費用対効果評価 | 英国財務省 [Green Book 2026](https://www.gov.uk/government/publications/the-green-book--2/the-green-book-2026)「Shortlist appraisal」。効果を金額に換算できる場合と、効果の単位当たりで評価する場合を区別した。 | `C05.uncertainty-assessment` で推定値が変わる影響も調べられるが、同一条件での費用と効果の比較に限ることもできる。 |
| [C05.feasibility-assessment](../data/capabilities/C05.feasibility-assessment.json) 実現可能性評価 | NASA [§4.2.1.2.4、§4.4](https://www.nasa.gov/reference/4-0-system-design-processes/)。要求の実現性と候補設計の成立条件を照合する。 | `C03.constraints-analysis` で条件を洗い出す場合も、提供済みの上限表で成立を判断できる場合もある。 |
| [C05.multi-criteria-evaluation](../data/capabilities/C05.multi-criteria-evaluation.json) 多基準評価 | 英国財務省 [Use of Multi-Criteria Decision Analysis](https://www.gov.uk/government/publications/green-book-supplementary-guidance-multi-criteria-decision-analysis/use-of-multi-criteria-decision-analysis-in-options-appraisal-of-economic-cases)（2024-05-16更新）§1、Swing weighting の説明。尺度と重みの違いによる順位の変化を扱う。 | `C03.success-criteria` で評価軸を明確にするほか、合意済みの評価表を使える。 |
| [C05.prioritization](../data/capabilities/C05.prioritization.json) 優先順位付け | Agile Business Consortium [What is MoSCoW Prioritization?](https://www.agilebusiness.org/resource/what-is-moscow-prioritization/)（2026-05-28）「Must Have」「MoSCoW Relating to a Specific Timeframe」。期間と必須性の関係を示す例。 | `C06.scheduling` に優先順位を渡せる。優先する範囲だけを決めて日付の割り当てを別に行うこともできる。 |
| [C05.strategy-tradeoff](../data/capabilities/C05.strategy-tradeoff.json) 戦略・トレードオフ分析 | NASA [§6.8.1.2.3–4](https://www.nasa.gov/reference/6-8-decision-analysis/)。評価方法と比較結果を判断目的に結び付ける。 | `C05.multi-criteria-evaluation` で利得と犠牲を比較できるほか、競合する二つの目標を定性的に対比するだけでもよい。 |
| [C05.uncertainty-assessment](../data/capabilities/C05.uncertainty-assessment.json) 不確実性評価 | 英国財務省 [Green Book 2026](https://www.gov.uk/government/publications/the-green-book--2/the-green-book-2026)「Sensitivity analysis and switching values」。前提が変わると判断が逆転する条件を扱う。 | `C12.statistical-analysis` で推定幅を算出するほか、明示した仮定ごとに結果を比べられる。 |

今回の関連はいずれも条件付きで、無条件の前提は登録しなかった。分野別の検索範囲、分類の正解、評価の重みは評価前に個別に定める。
