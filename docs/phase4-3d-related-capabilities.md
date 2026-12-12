# Phase 4.3d — 関連先でも能力の違いを読めるようにする

[前の段階](phase4-3c-mapped-capabilities.md)では、27件の詳細定義から51本の関連をたどれた。リンク先のうち26件には名称と分類しかなく、移動しても何を受け取り何を返す能力かを確認できなかった。そこで、この26件の定義を補い、関連を38本追加した。**詳細定義は53件、正方向の関連は89件**となり、すべての関連先で入出力・検証条件・リスクを読める。

起点は `d861060e875e3800552504855f3535c4db020515` と、その上のローカル変更（Phase 4.3b・4.3c）。[記述ガイドライン](capability-enrichment-guidelines.md)に従い、資料を2026-12-12（JST）に確認した。以下の各行は、左列の能力から右列に挙げた能力への `related_ids` を説明する。資料は定義の参考にしたもので、各関係の採否は本カタログの判断である。

## 1. 実行する前と、実行した後

例として、チームの共有画面に新しい集計表を掲載する場面を考える。担当者が対象版を承認したこと、作業者に更新権限があること、掲載先の準備が整ったこと、集計表が実際に更新されたことは、別々に確認できる。一つの記録から残りの成功を推定しない。

| 能力 | 一次資料と採用した点 | 関連を使う場面と代替経路 |
|---|---|---|
| [C10.api-operation](../data/capabilities/C10.api-operation.json) API操作 | [OpenAPI 3.1.2](https://spec.openapis.org/oas/v3.1.2.html#operation-object) §4.8.10。HTTP APIの個々の操作に、入力と応答の取り決めがある。仕様の存在だけでは実行結果は分からない。 | `C20.interface-conformance` で仕様との一致を検査できる。既知の操作の呼び出しだけなら、別途の適合試験は不要。`C22.authentication-authorization` による権限判定は提供側が担う場合もある。 |
| [C10.environment-initialization](../data/capabilities/C10.environment-initialization.json) 実行環境の構築・初期化 | [OCI Runtime Specification v1.2.1](https://github.com/opencontainers/runtime-spec/blob/v1.2.1/runtime.md)「State」「Lifecycle」「Create」。設定に沿った環境の用意と、対象処理の開始とを区別した。 | `C19.configuration-pinning` で構成を固定し、`C20.dependency-resolution` で必要な組み合わせを選べる。両方を済ませた環境のひな型から初期化することもできる。 |
| [C10.gui-operation](../data/capabilities/C10.gui-operation.json) GUI操作 | Microsoft [UI Automation Overview](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/ui-automation-overview)（.NET Framework、2021-09-15更新）「Providers and Clients」。画面要素を識別して操作する経路を採用した。 | `C11.visual-recognition` で表示から探すほか、要素の識別情報を使える。`C11.system-state-observation` で内部状態を確認する代わりに、画面に表示された値だけで判定できる課題もある。 |
| [C10.network-operation](../data/capabilities/C10.network-operation.json) ネットワーク操作 | [RFC 9293](https://www.rfc-editor.org/rfc/rfc9293.html#section-2.2)（2022年8月）§2.2、§3.9.1.1。TCPの接続とデータ転送を例に、送受信と相手側の業務処理を区別した。TCPの性質を全通信に広げない。 | `C11.system-state-observation` で接続状態を補足できる。双方に残る送受信結果の照合だけで足りる場合もある。 |
| [C11.system-state-observation](../data/capabilities/C11.system-state-observation.json) システム状態観測 | [OpenTelemetry Metrics Data Model](https://opentelemetry.io/docs/specs/otel/metrics/data-model/#temporality)（閲覧時 OTel 1.63.0）「Temporality」。観測時点と観測が途切れた区間を扱う。ゼロと欠測を区別する。 | `C21.preflight-check` に観測値を渡せる。状態を記録するだけなら、作業開始の可否まで決める必要はない。 |
| [C17.approval-management](../data/capabilities/C17.approval-management.json) 承認管理 | GitHub Docs [Reviewing deployments](https://docs.github.com/en/enterprise-server@3.17/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments)（Enterprise Server 3.17）「Approving or rejecting a job」。承認待ちの対象、環境と判断を対応付ける例。 | `C21.preflight-check` の際に有効な承認を確認できる。承認記録を作る段階では後続作業がまだ予定されていない場合もある。 |
| [C21.preflight-check](../data/capabilities/C21.preflight-check.json) 実行前提条件の確認 | Kubernetes [kubeadm init](https://kubernetes.io/docs/reference/setup-tools/kubeadm/kubeadm-init/#init-workflow)（閲覧時 v1.37）「Init workflow」。変更を加える前に確認し、警告と開始を妨げる不備を分ける。 | `C22.authentication-authorization` の結果を確認する作業がある。入力形式や空き容量だけを確かめる場合もある。 |
| [C22.authentication-authorization](../data/capabilities/C22.authentication-authorization.json) 認証・認可 | NIST [SP 800-63B-4](https://csrc.nist.gov/pubs/sp/800/63/b/4/final)（2025年7月）と [SP 800-162](https://csrc.nist.gov/pubs/sp/800/162/upd2/final)（2019-08-02更新）の各 Abstract。主体の確認と、対象・操作・条件に照らした権限の判定を分けた。属性による認可は一例。 | `C17.approval-management` の承認記録が許可条件の一つになる場合がある。既に付与された権限の範囲内なら、操作ごとに個別の承認を求めるとは限らない。 |

## 2. 作る、記録する、戻す

資料を新版に差し替え、翌日、同じ内容を元に戻したとする。開始時点と終了時点の**差分**が空でも、**変更追跡**の記録には二回の変更が残る。別の作業環境に同じ版を用意するには**構成固定**が、成果物を何から作ったかを後で説明するには**来歴管理**が役に立つ。

| 能力 | 一次資料と採用した点 | 関連を使う場面と代替経路 |
|---|---|---|
| [C13.static-inspection](../data/capabilities/C13.static-inspection.json) 静的検査 | NASA [NPR 7150.2D](https://nodis3.gsfc.nasa.gov/displayDir.cfm?Internal_ID=N_PR_7150_002D_&page_name=Chapter5) §5.3、Python [ast](https://docs.python.org/3.12/library/ast.html)（閲覧時の文書は3.12.16）冒頭。作業成果を読み取る検査と、構文構造を機械的に調べる方法の両方を含めた。 | `C13.test-design` に静的な指摘を渡し、実行して確かめるケースを作れる。文書の矛盾など、検査だけで特定できるものもある。 |
| [C14.packaging](../data/capabilities/C14.packaging.json) パッケージング | PyPA [Wheel distribution format](https://packaging.python.org/en/latest/specifications/binary-distribution-format/)（2026-11-29更新）「File contents」。収録物と付随情報を受け渡し可能な単位にまとめる例。公開やインストールは別工程。 | `C19.artifact-provenance` の情報を添えたり、`C20.dependency-resolution` で同梱物を選んだりする場合がある。指定済みのファイル一式をまとめる場合もある。 |
| [C19.artifact-provenance](../data/capabilities/C19.artifact-provenance.json) 成果物来歴管理 | [SLSA Provenance v1.0](https://slsa.dev/spec/v1.0/provenance)「buildDefinition」「resolvedDependencies」「runDetails」。成果物と入力・作成記録を対応付け、記録が完全とは限らないことを扱う。 | `C19.version-control` の版と `C14.build` の処理記録を結び付けられる。手作業で作った資料でも、元資料の識別子と編集記録で来歴を残せる。 |
| [C19.change-tracking](../data/capabilities/C19.change-tracking.json) 変更追跡 | Git [git-log 2.50.0](https://git-scm.com/docs/git-log/2.50.0)「Description」「--follow」。対象と範囲を絞って過去の変更をたどる。履歴に記録されていない変更は確定できない。 | `C19.version-control` の履歴のほか、業務上の変更記録からも追跡できる。 |
| [C19.configuration-pinning](../data/capabilities/C19.configuration-pinning.json) 構成固定 | pip [Repeatable Installs](https://pip.pypa.io/en/stable/topics/repeatable-installs/)（閲覧時 v26.3.1）「Pinning the package versions」「Hash-checking」。版と内容の識別を分けた。環境全体の一致は別途確かめる。 | `C20.dependency-resolution` の結果を固定し、`C19.version-control` で管理できる。提供された設定表の値を直接固定する方法もある。 |
| [C19.state-restoration](../data/capabilities/C19.state-restoration.json) 状態復元 | Git [git-restore 2.50.0](https://git-scm.com/docs/git-restore/2.50.0)「Description」「--source」。復元元と対象範囲を選ぶ例。外部の処理まで取り消せるとは限らない。 | `C21.checkpointing` で保存した状態のほか、過去の版や提供されたバックアップも復元元になる。 |
| [C20.dependency-resolution](../data/capabilities/C20.dependency-resolution.json) 依存関係解決 | pip [Dependency Resolution](https://pip.pypa.io/en/stable/topics/dependency-resolution/)（閲覧時 v26.3.1）「Backtracking」。候補の制約が合わない場合の再選択を例に、解がない場合と探索が未完了の場合を分けた。 | 選択結果を `C19.artifact-provenance` に残せる。実際に成果物を作る前にも、候補の組み合わせだけを求められる。 |
| [C20.interface-conformance](../data/capabilities/C20.interface-conformance.json) インターフェース適合 | [OpenAPI 3.1.2](https://spec.openapis.org/oas/v3.1.2.html#operation-object) §4.8.10、§4.8.12–4.8.13、§4.8.16。操作・入力・応答を記述する仕様を、受け渡しの検査基準に使う。 | `C13.dynamic-testing` で応答を採取する代わりに保存済みの記録も使える。`C13.validation` で用途への適切さを調べる前に、受け渡しの不一致だけを確認できる。 |
| [C21.checkpointing](../data/capabilities/C21.checkpointing.json) チェックポイント保存 | Apache Flink [Checkpointing](https://nightlies.apache.org/flink/flink-docs-release-2.1/docs/dev/datastream/fault-tolerance/checkpointing/)（閲覧時の文書は v2.1.1）冒頭と「Prerequisites」。処理状態と入力位置を合わせて保存する。外部操作の重複防止は別に確認する。 | `C19.configuration-pinning` で再開時の構成を合わせられる。同じ環境内で処理状態と入力位置だけを保存する方式もある。 |
| [C21.retry-control](../data/capabilities/C21.retry-control.json) 再試行制御 | Kubernetes [Jobs](https://kubernetes.io/docs/concepts/workloads/controllers/job/#pod-backoff-failure-policy)（閲覧時 v1.37）「Pod backoff failure policy」「Job termination and cleanup」。失敗回数や期限で再試行を制限する例。 | `C21.preflight-check` で条件を再確認したり、`C19.state-restoration` で元の状態を復元したりすることがある。状態を変更しない照会では、再試行条件と間隔だけで扱える場合もある。 |

## 3. 観察から説明まで

店の来客数を調べるとき、入口の映像で同じ人を追跡できた範囲、記録が欠けた時間帯、時間帯ごとの延べ人数は、それぞれ別の情報である。欠測を来客ゼロとして集計すると、後段の推定や仮説にも誤りが伝わる。どこまで観測でき、何を仮定したかを各段階で残す。

| 能力 | 一次資料と採用した点 | 関連を使う場面と代替経路 |
|---|---|---|
| [C01.evidence-synthesis](../data/capabilities/C01.evidence-synthesis.json) 根拠・知見の統合 | Cochrane Handbook [第12章](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-12)（v6.5、2024年版、当該章は2019年10月更新）「Key Points」「12.1」。比較可能性、集約方法の限界、個々の根拠を読める提示方法を採用した。 | `C01.information-extraction` で取り出した項目のほか、提供済みの要約も使える。`C12.statistical-analysis` に適さない知見も条件別に並べて共通点や対立点を整理できる。 |
| [C02.context-assembly](../data/capabilities/C02.context-assembly.json) 文脈組み立て | Anthropic [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)（2025-09-29）「Context engineering vs. prompt engineering」、Liu ほか [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/)（TACL、2024年）Abstract。情報量と配置の両方を検討する。特定の配置がすべての環境に適するとは仮定しない。 | `C01.evidence-synthesis` で整理した知見や `C01.provenance-tracing` で特定した根拠を含められる。短い作業指示と現在の状態だけで足りる場合もある。 |
| [C04.hypothesis-formation](../data/capabilities/C04.hypothesis-formation.json) 仮説形成 | JPL [The Anatomy of a Compelling Science Story](https://science.nasa.gov/wp-content/uploads/2023/04/2_PIL_Anatomy_of_a_Compelling_ScienceStoryfinal.pdf)（資料内の著作権表示は2021年、版番号なし）「What Makes a Good Hypothesis?」。一つの問いに複数の仮説を考え、観測できる予測と対応付ける。 | `C01.evidence-synthesis` の結果や `C08.behavior-modeling` で示した規則から仮説を導ける。単一の観察から言葉で検証可能な予測を立てる方法もある。 |
| [C08.behavior-modeling](../data/capabilities/C08.behavior-modeling.json) 挙動モデリング | W3C [SCXML 1.0](https://www.w3.org/TR/2015/REC-scxml-20150901/)（2015-09-01勧告）§3.1.1、§3.5。状態、事象と遷移の対応を使い、挙動を規則で表す例。特定の表記法は求めない。 | `C11.system-state-observation` で得た時系列を規則の確認に使える。まだ稼働していない対象は仕様からモデルを作れる。 |
| [C11.visual-recognition](../data/capabilities/C11.visual-recognition.json) 画像・映像認識 | Lin ほか [Microsoft COCO](https://arxiv.org/abs/1405.0312v3)（v3、2015-02-21）Abstract、Google Cloud [Track objects](https://docs.cloud.google.com/video-intelligence/docs/object-tracking)（2026-12-05更新）冒頭。画像内の物体の識別と、映像中の時間に沿った位置の対応を区別した。 | `C01.information-extraction` で認識結果を資料中の特定項目と対応付けられる。場面の分類だけなら項目の抽出は必要ない。 |
| [C12.data-quality-check](../data/capabilities/C12.data-quality-check.json) データ品質検査 | 英国政府 [The Government Data Quality Framework](https://www.gov.uk/government/publications/the-government-data-quality-framework/the-government-data-quality-framework)（2020-12-03公開）「Core data quality dimensions」。欠損の少なさ、重複の有無、値の正しさを別々に判定する。 | `C12.transformation-aggregation` で欠損率などを集計できる。個々の値を正解と照合するだけの検査もある。 |
| [C12.statistical-analysis](../data/capabilities/C12.statistical-analysis.json) 統計解析 | NIST/SEMATECH [e-Handbook of Statistical Methods](https://doi.org/10.18434/M32189)、[§7.1.3](https://www.itl.nist.gov/div898/handbook/prc/section1/prc13.htm)、[§7.1.4](https://www.itl.nist.gov/div898/handbook/prc/section1/prc14.htm)（オンライン版、参照節に版番号なし）。仮説検定で棄却できるかと、推定値の不確実性を区別する。 | `C12.data-quality-check` の結果を分析の前提に使える。`C12.transformation-aggregation` で集計した値も扱える。検査済み標本や既知の要約量が提供される場合は両工程をやり直す必要はない。 |
| [C12.transformation-aggregation](../data/capabilities/C12.transformation-aggregation.json) 変換・集計 | PostgreSQL 19 [Table Expressions](https://www.postgresql.org/docs/19/queries-table-expressions.html) §7.2、§7.2.3。行の絞り込みとグループごとの集計によって結果の粒度が変わることを採用した。 | `C20.format-conversion` で出力を別の形式に移せる。同じ形式のまま単位や集計粒度だけを変えることもできる。 |

## 解釈と検証の範囲

以上の関連は入力を受け渡す場面や、似た結果を別の観点で確認する場面を示す。今回確認した経路には別の手段があるため、26件とも `requires_ids` は空配列にした。これは現実の作業で権限、資源、事前確認などの条件を省けるという意味ではない。

確認対象はカタログの定義、参照関係と表示。分類、ツールとの対応、評価、証拠は変えていない。実行環境ごとの許容誤差、データの品質基準、承認の有効期間や再試行の上限は実際の試験前に個別に定める。

### 2026-12-12 のローカル検証

作成担当とは別の2つのAIレビュー担当が第1・2節と第3節を分担し、分類、一次資料との対応、関連の理由を確認した。指摘を受けてPythonとFlinkの文書の版を補った。登録した関連は、各節の JSON から数え直すと順に11件、15件、12件となる。

| 確認 | 結果 |
|---|---|
| `python scripts/validate.py`、`python -m unittest discover -s tests` | カタログ検証と135テストが合格。全89件の関連の参照先に詳細があり、逆方向の重複は0件。 |
| `python scripts/search.py` | 新規26件のIDと日本語名で計52回検索し、対象の定義と空の評価一覧を確認。 |
| `python tests/mcp_smoke.py` と新規起動したローカルMCPの追加照合 | 4ツールの通信試験が合格。能力189件の詳細と関係、対応手段16件の逆引き、既存評価17件の絞り込みを確認。 |
| `python scripts/check_site_js.py` と[オフラインブラウザ試験](capability-search.md) | 1280×900ライト表示・375×812ダーク表示で全89件の関連先と逆引き元を照合。実データにない必須条件、未解決の参照、未記録の状態は別の試験用ページで確認。 |

常駐中のMCPは起動時点のデータを保持する。変更を確認するには更新版のカタログを使って接続し直す。
