# Phase 4.3c — 対応手段のある能力の定義をそろえる

2026-12-12（JST）、`d861060e875e3800552504855f3535c4db020515` に[前回の4件](phase4-3b-capability-boundaries.md)を加えた状態から調査した。評価が登録されている一般能力17件のうち、入出力・検証条件・リスクがそろっていたのは6件。今回は残る11件にこれらの情報と関連22件を追加した。

**能力の定義は、個々のツールができることより広い。** 例えば「静止画 ImageMagick」で画像生成・編集が見つかる。既存の評価が記録しているのは切り抜きと寸法変更までで、新規生成の実績は示していない。検索で候補を見つけたら、対象の操作、確認条件、実行結果を個別に確認する。

## どこまで確認できるか

左列から能力の定義、中央列から既存の評価記録を開ける。右列の例は、能力が扱う範囲と判定方法を説明するために作成した例である。

| 能力 | 既存の評価が扱う範囲 | 判定を分ける例 |
|---|---|---|
| [シミュレーション](../data/capabilities/C08.simulation.json) | [ngspice](../data/assessments/assessment.ngspice.ngspice.pilot.json) の回路解析のバッチ実行 | 既知のモデルで期待した数値が出るかと、そのモデルで現実の対象を十分に表せるかは別に調べる。 |
| [画像生成・編集](../data/capabilities/C09.image-editing.json) | [ImageMagick](../data/assessments/assessment.imagemagick.imagemagick.batch02.json) による既存画像の切り抜き・寸法変更 | 指定した図形を一から作る課題と、既存の図の一部だけを直して他の部分を保つ課題を分ける。 |
| [データベース操作](../data/capabilities/C10.database-operation.json) | [PostgreSQL](../data/assessments/assessment.postgres.postgres.batch02.json) に対する SQL の送信と結果取得 | 該当行が0件の照会は成功し得る。権限不足で結果を取得できなかった場合と区別する。 |
| [妥当性確認](../data/capabilities/C13.validation.json) | [jsonschema](../data/assessments/assessment.python-jsonschema.jsonschema.batch02.json) による指定スキーマへの適合確認 | 数値の型が正しくても、単位が違えば目的の計算には使えない。構造の合否と用途への適否を分ける。 |
| [ビルド](../data/capabilities/C14.build.json) | [Ninja](../data/assessments/assessment.ninja-build.ninja.batch02.json) による定義済みターゲットの構築 | 入力を変えた後に成果物へ反映されたかを調べる。前回のファイルが残っているだけでは成功と判定できない。 |
| [リスク管理](../data/capabilities/C17.risk-management.json) | [NIST AI RMF](../data/assessments/assessment.nist.ai-rmf.pilot.json) が示す管理手順 | 対策を計画した後も監視値が基準を超えれば、対応を見直す。計画の存在だけでリスク低減を主張しない。 |
| [差分取得](../data/capabilities/C19.diff-retrieval.json) | [Git](../data/assessments/assessment.git.git.pilot.json) による作業ツリーやコミットの比較 | 二つのファイルを比較できれば、版を保存していなくても差を取り出せる。比較できなかった対象を差分なしに含めない。 |
| [版管理](../data/capabilities/C19.version-control.json) | [Git](../data/assessments/assessment.git.git.batch02.json) でのローカルの記録・分岐・履歴参照 | 同じ内容に戻した場合でも、どの変更を経てその版に至ったかを履歴から区別する。 |
| [データ形式変換](../data/capabilities/C20.format-conversion.json) | [Pandoc](../data/assessments/assessment.jgm.pandoc.phase1.json) の文書形式変換 | 変換先でファイルが開けても、必要な表の構造や値が失われていれば保持条件を満たさない。 |
| [プロトコル接続](../data/capabilities/C20.protocol-connection.json) | [RFC 9110](../data/assessments/assessment.ietf.rfc9110.pilot.json) が提供する HTTP の知識 | 拒否応答を正しく受信できた場合、規約に沿った通信は成立していても依頼した処理は拒否されている。仕様書自体は通信を実行しない。 |
| [中断・再開](../data/capabilities/C21.pause-resume.json) | [Temporal](../data/assessments/assessment.temporalio.temporal.phase1.json) による障害後のワークフロー継続 | 明示的な一時停止と障害後の復旧は個別に確認する。処理の継続には、同じプロセスのメモリを保つ方法以外もある。 |

## 関連を登録した理由

各行の左側から右側の2件へ `related_ids` を登録し、逆方向は `related_from` で取得する。右側は、作業を組み合わせる場面と、その能力を別途実行しなくても成立する例を示す。調査した範囲で無条件に必要と判断できる前提はなく、11件とも `requires_ids` を空配列にした。

| 登録元 | 関連先と使い分け |
|---|---|
| `C08.simulation` | `C08.behavior-modeling` で作ったモデルのほか、提供されたモデルを使える。`C13.validation` で用途への適合を確認する前にも模擬結果を得られる。 |
| `C09.image-editing` | `C11.visual-recognition` で対象を特定する場合も、座標を直接指定する場合もある。`C20.format-conversion` は保存形式を変えるときに接続し、同じ形式のまま編集することもできる。 |
| `C10.database-operation` | `C12.transformation-aggregation` に照会結果を渡せるが、行の参照だけでも完了する。`C22.authentication-authorization` は接続時などに関わる。認証済みの接続を受け取る場合も、付与された権限の範囲は守る。 |
| `C13.validation` | `C13.test-design` で判定方法を用意するほか、既存の基準も使える。`C12.data-quality-check` は入力データを吟味するときに役立つが、利用者の操作を直接観察して判断する課題もある。 |
| `C14.build` | `C20.dependency-resolution` で依存物を選ぶ工程は、必要な版が用意済みなら省ける。`C14.packaging` は生成物を配布単位にまとめる後工程の一例。 |
| `C17.risk-management` | `C17.approval-management` で受容判断を記録する場合がある。承認前にも分析や対応案の作成はできる。`C21.preflight-check` に実行条件を渡すほか、運用中の監視値からも見直せる。 |
| `C19.diff-retrieval` | `C19.change-tracking` で記録した状態や、直接受け取った二つの内容を比較できる。結果は `C13.static-inspection` の対象を絞る材料になるが、検査まで実施する必要はない。 |
| `C19.version-control` | `C19.diff-retrieval` で版の差を調べられる。各版の全体を保存する方式では差の抽出は必須ではない。`C19.state-restoration` に履歴を使えるが、記録だけなら復元を伴わない。 |
| `C20.format-conversion` | `C02.document-ingestion` で取り込んだ文書のほか、既に渡された構造化データも変換できる。`C20.interface-conformance` で受け取り側の要件を確かめる場面も、指定形式のファイルを作って完了する場面もある。 |
| `C20.protocol-connection` | `C10.network-operation` による通信経路の準備を伴う場合と、既存の通信路を使う場合がある。`C10.api-operation` は接続の利用例で、アプリケーションの操作を伴わない通信試験もできる。 |
| `C21.pause-resume` | `C21.checkpointing` で保存した状態や、保持された実行状態から継続できる。`C21.retry-control` は失敗した処理をやり直すときに関わる。未処理の次の段階へ進むだけなら再試行を要しない。 |

## 定義に使った一次資料

確認日は全件2026-12-12（JST）。以下の版は定義の根拠として参照した資料の版である。既存の評価で対象版が未記録のものはそのままにした。オンライン版で版番号のないページは閲覧日と参照箇所を示す。

| 能力 | 参照箇所 | 定義に取り入れた点と限界 |
|---|---|---|
| `C08.simulation` | W3C Note [Simulation Reference Markup Language](https://www.w3.org/TR/2002/NOTE-SRML-20021218/)（2002-12-18）§1、§1.1 | モデルの作成、模擬実行、結果の評価を分けた。提案文書にある個別の記述言語は要件に含めない。 |
| `C09.image-editing` | OpenAI [Image generation](https://developers.openai.com/api/docs/guides/image-generation)「Image API」（版番号のないオンライン版）、ImageMagick [Command-line Options](https://imagemagick.org/command-line-options/) の `-crop`、`-resize`（閲覧時の最新安定版表示は v7.1.2-37） | 新規生成、局所編集、幾何変換を異なる課題で確認する。入力形式を文章指示に限定しない。 |
| `C10.database-operation` | PostgreSQL 19 [psql](https://www.postgresql.org/docs/19/app-psql.html)「Description」、[§3.4 Transactions](https://www.postgresql.org/docs/19/tutorial-transactions.html) | 指示の送信と結果の取得、複数の更新をまとめた確定・取消しを区別する。すべてのデータベースで同じ確定方法を仮定しない。 |
| `C13.validation` | [JSON Schema Validation Draft 2020-12](https://json-schema.org/draft/2020-12/json-schema-validation) §6（`draft-bhutton-json-schema-validation-01`、2022-06-16公開、同年12月18日に期限を迎えた Internet-Draft）、NASA [Systems Engineering Handbook §5.4 Product Validation](https://www.nasa.gov/reference/5-4-product-validation/)（Web版、2023-07-26更新）§5.4.1.2 | 前者は構造上の制約を検査し、後者は想定環境で利用者の期待を満たすかを扱う。この二つを同じ「合格」にまとめず、判定対象を明記する。 |
| `C14.build` | [CMake 3.31.12 cmake-buildsystem(7)](https://cmake.org/cmake/help/v3.31/manual/cmake-buildsystem.7.html)「Introduction」、[The Ninja build system](https://ninja-build.org/manual.html)（v1.13.1）「Comparison to Make」「Conceptual overview」 | 対象同士の依存関係と再生成条件を使い、設定の準備と成果物の生成を区別する。全体の再構築しか行えない方式もある。 |
| `C17.risk-management` | NIST [AI RMF 1.0](https://nvlpubs.nist.gov/nistpubs/AI/NIST.AI.100-1.pdf)（NIST AI 100-1、2023年）Table 4、MANAGE 1.2–1.4、4.1–4.3 | 優先順位、対応後に残るリスク、監視と見直しを扱う。AIを対象とする枠組みの個々の手順を他分野の義務とはしない。 |
| `C19.diff-retrieval` | Git [git-diff 2.49.0](https://git-scm.com/docs/git-diff/2.49.0)「Description」「Options」の `--no-index` と `--exit-code` | 履歴外の二つの内容も比較できる。差があったかどうかと、比較処理を正常に完了できたかを分けて記録する。 |
| `C19.version-control` | Git [git-commit](https://git-scm.com/docs/git-commit/2.50.0)、[git-log](https://git-scm.com/docs/git-log/2.50.0)（ともに2.50.0）「Description」 | 記録対象を選び、新しい版を履歴に加えて後からたどる。特定の履歴構造や外部サービスへの公開を要件にしない。 |
| `C20.format-conversion` | [Pandoc User’s Guide](https://pandoc.org/MANUAL.html)（版番号のないオンライン版）「Description」「Specifying formats」 | 入力の解釈と出力への書き出しを分け、表現力の違いによる損失を扱う。中間表現の採用自体は必須としない。 |
| `C20.protocol-connection` | IETF [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#section-3.4)（2022年）§3.4、§15、[RFC 6455](https://www.rfc-editor.org/rfc/rfc6455.html#section-4)（2011年）§4 | HTTP の要求・応答と、WebSocket の通信開始時の合意を対比した。やり取りの成立条件は規約ごとに決める。 |
| `C21.pause-resume` | Kubernetes [Jobs — Suspending a Job](https://kubernetes.io/docs/concepts/workloads/controllers/job/#suspending-a-job)（閲覧時の文書は v1.37、当該機能は v1.24 以降安定）、Temporal [What is Durable Execution?](https://docs.temporal.io/durable-execution)（版番号のないオンライン版） | 前者はジョブの一時停止時に未完了の実行単位が終了し得る。後者は障害をまたぐ進捗の保持を扱う。同じ作業の継続と、実行中のプロセス自体の保持を区別する。 |

## 確認方法と残る課題

同じ手段が複数の能力を支える例は、次の検索で比較できる。

```sh
python scripts/search.py "Git 比較規則"
python scripts/search.py "Git 履歴"
python scripts/search.py "構造 jsonschema" --format json
```

最初の2件はそれぞれ差分取得と版管理に対応する。3件目は `matches` 内の `assessment.conditions` と `support_evidence_ids` が指す根拠を確認する。Web版では「能力の詳細」に記した検証条件と、手段ごとの「評価の詳細」を分けて読める。

比較規則、画質の許容差、リスクの優先基準、再開後にどこまで再処理を許すかは、用途ごとに決める必要がある。今回は能力定義の整備に限定し、登録ツールの動作試験、特定環境での利用可否の判断、評価・証拠水準の変更は行っていない。

### 確認結果

2026-12-12（JST）、作成担当とは別のAIエージェントが、11件の分類、一次資料と評価の範囲、関連22件の理由を照合した。指摘を受けて、JSON Schemaの草案識別子と状態、ImageMagickとKubernetesの閲覧時の版表示を明記した。

CLIと新規起動したローカルMCPでは、11件すべてで説明中の語と対応手段名を組み合わせた検索が意図した1件に一致した。Web版では能力の定義と評価を別々に表示し、直接の関連先と逆引き元の間を移動できることを確認した。次の[関連先の調査](phase4-3d-related-capabilities.md)では、移動先でまだ説明のなかった26件を扱った。
