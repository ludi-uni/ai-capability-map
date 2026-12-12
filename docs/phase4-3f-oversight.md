# Phase 4.3f — 統制記録と実行制御の能力定義

調査の起点は `4696ab12c636f4caee52a7e673b035e0d4174f34`。2026-12-12 JST に、以下の公開一次資料を確認して10件を補完した。資料は定義、入出力又は検証境界の根拠に限って用い、特定製品の対応、性能又は個別の適法性を保証しない。法令・契約・知財管理は高水準の記録・義務管理であり、法的判断、解釈又は助言ではない。

## C17 統制・監督

| 能力 | 直接資料（版・確認箇所） | 限定した判断と境界 |
| --- | --- | --- |
| [C17.audit-trail](../data/capabilities/C17.audit-trail.json) 監査証跡管理 | NIST [Audit trail glossary](https://csrc.nist.gov/glossary/term/audit_trail)（CNSSI 4009-2022、Definitions、オンライン版） | 操作から結果までを再構成できる時系列記録を採用した。報告は記録を説明する段階であり、監査証跡そのものではない。運用上のセキュリティ設定は扱わない。 |
| [C17.exception-management](../data/capabilities/C17.exception-management.json) 例外管理 | NIST [SP 800-61 Rev. 3](https://doi.org/10.6028/NIST.SP.800-61r3)（2025年4月）RS.MA-02、RS.MA-03、対応状況の記録（p.27） | 報告を受け付け、分類・優先付けを行い、次の対応と状況を記録する例。情報セキュリティ事象の管理から、一般の業務例外に共通する記録項目を取り出した。 |
| [C17.legal-contract-ip](../data/capabilities/C17.legal-contract-ip.json) 法令・契約・知財管理 | WIPO [Technology Transfer Agreements](https://www.wipo.int/en/web/technology-transfer/agreements) の契約条件、[IP Audit](https://www.wipo.int/en/web/business/ip-audit)「Inventory」「Ownership and other rights」（Web版、版番号なし） | 対象と契約・権利に関する書類の対応付けを採用。法令については、提供された適用条件の記録に限定し、確認状況や期限を追う部分は独自の管理例とした。個別の法的解釈を行わない。 |
| [C17.policy-management](../data/capabilities/C17.policy-management.json) 規則管理 | NIST [Cybersecurity Framework 2.0](https://doi.org/10.6028/NIST.CSWP.29)（2024-02-26）GV.PO-01、GV.PO-02 | 方針の制定、周知、見直しを管理する例。未承認・有効・失効を区別する版管理はこのカタログの検証条件。 |
| [C17.role-management](../data/capabilities/C17.role-management.json) 責任・役割管理 | NASA [Systems Engineering Handbook Rev. 2](https://www.nasa.gov/reference/6-1-technical-planning/) §6.1.1.2.5、NIST [CSF 2.0](https://doi.org/10.6028/NIST.CSWP.29)（2024-02-26）GV.RR-02 | 関係者の役割と責任、権限の明示と周知を扱う。担当が変わる例では独自に有効時点を確認する。個別作業を渡す委任とは分ける。 |

## C21 実行制御

| 能力 | 直接資料（版・確認箇所） | 限定した判断と境界 |
| --- | --- | --- |
| [C21.cancellation](../data/capabilities/C21.cancellation.json) 停止・キャンセル | Microsoft Learn [Cancellation in managed threads](https://learn.microsoft.com/en-us/dotnet/standard/threading/cancellation-in-managed-threads)（オンライン版、"Listening by Polling" と `OperationCanceledException`） | 停止要求への協調的な応答と結果状態を採用した。停止要求は即時の強制終了又は既存結果の削除を意味しない。 |
| [C21.constraint-maintenance](../data/capabilities/C21.constraint-maintenance.json) 実行制約維持 | Kubernetes v1.37 [Resource Management](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) の limits と [Job](https://kubernetes.io/docs/reference/kubernetes-api/batch/job-v1/) の activeDeadlineSeconds、[OpenMP 5.2](https://www.openmp.org/wp-content/uploads/OpenMP-API-Specification-5-2.pdf#page=343) §15.9.5 | 実行中の資源上限、時間制限、処理順の制約を扱う別々の例。操作範囲の確認と制約の競合を扱う検査は本カタログで定めた。 |
| [C21.execution-state](../data/capabilities/C21.execution-state.json) 実行状態管理 | Microsoft Learn [.NET 10 TaskStatus](https://learn.microsoft.com/en-us/dotnet/api/system.threading.tasks.taskstatus?view=net-10.0)「Fields」、Kubernetes v1.37 [Condition](https://kubernetes.io/docs/reference/kubernetes-api/definitions/condition-v1-meta/) の lastTransitionTime・reason | 状態と遷移時点・理由を対応付ける。個別の状態を連ねて履歴を保持する部分は本カタログの判断。 |
| [C21.parallel-execution](../data/capabilities/C21.parallel-execution.json) 並列実行管理 | OpenMP 5.2（2021年11月）[§12.5 task](https://www.openmp.org/spec-html/5.2/openmpse73.html)、[§15.9.5 depend](https://www.openmp.org/wp-content/uploads/OpenMP-API-Specification-5-2.pdf#page=343)、Kubernetes v1.37 [Jobs](https://kubernetes.io/docs/concepts/workloads/controllers/job/)「Controlling parallelism」 | 作業単位の依存関係と同時実行数の管理を異なる実装例から採用。個別作業の失敗が他の作業に及ぼす影響は事前の規則で判定する。 |
| [C21.result-collection](../data/capabilities/C21.result-collection.json) 実行結果回収 | Microsoft Learn [.NET 10 TaskFactory.ContinueWhenAll](https://learn.microsoft.com/en-us/dotnet/api/system.threading.tasks.taskfactory.continuewhenall?view=net-10.0)「Examples」、W3C [PROV-DM](https://www.w3.org/TR/2013/REC-prov-dm-20130430/)（2013-04-30勧告）§5.1–5.2 | 複数の処理の完了状態と結果の由来を記録する。重複、形式不一致、回収漏れの確認はこのカタログで加えた検証条件。 |

## 関係、代替経路及び依存

全10件の `requires_ids` は明示的に `[]` とした。入力として対象、条件文書、実行情報又は既存の結果が提供されれば、列挙した能力なしでも各能力の定義を満たす経路があるためである。`related_ids` は追跡上の接続を示すだけで必須順序ではなく、逆方向の同じ参照は追加していない。

| 能力 | 登録した一方向の関係と理由 | 代替経路と使い分け |
| --- | --- | --- |
| C17.audit-trail | `C16.reporting` で説明する経緯を証跡からたどれる。 | 経緯を追える記録の保存だけなら、読み手向けの報告書を作る必要はない。記録の再構成と説明文の作成は異なる。 |
| C17.exception-management | `C18.failure-analysis` に例外の発生状況を渡し、原因を調べられる。 | 原因が既知の例外は分析せず管理できる。例外状態の更新と原因確定は異なる。 |
| C17.legal-contract-ip | `C16.stakeholder-coordination` で各義務の担当や確認先を調整できる。 | 単一の既定担当がある場合は協調なしに記録できる。義務を記録することと法的判断は異なる。 |
| C17.policy-management | `C16.stakeholder-coordination` で規則の適用範囲や周知先を関係者と調整できる。 | 既定の配布先なら協調なしに版を管理できる。版管理と順守確認は異なる。 |
| C17.role-management | `C16.delegation` に際して、役割の記録から渡す責任と権限の範囲を確認できる。 | 固定済みの担当表を参照する作業は新たな委任を要しない。役割の割当と作業の引渡しは異なる。 |
| C21.cancellation | `C21.execution-state` で停止要求の受理から実際の停止までをたどれる。 | 開始前に作業を取り消す場合にも、詳細な状態履歴なしに停止を記録できる。停止要求と完了状態は異なる。 |
| C21.constraint-maintenance | `C21.execution-state` から現在の処理段階を取得し、守るべき条件を照合できる。 | 利用する基盤から経過時間や消費量が渡される場合は、別途の状態遷移管理をせずに上限と比較できる。制約充足と実行の進行は異なる。 |
| C21.execution-state | `C21.result-collection` に完了や失敗の記録を渡し、回収した結果の過不足を調べられる。 | 状態だけを表示して結果を集めない経路がある。状態遷移と結果の集約は異なる。 |
| C21.parallel-execution | `C21.result-collection` で並行して進めた作業の結果を実行ごとに集められる。 | 同時実行中に個別状態のみを見る経路がある。実行の調整と結果の集約は異なる。 |
| C21.result-collection | `C16.reporting` で集めた結果の意味と未回収分を説明できる。 | 内部で結果を照合するだけなら報告を作らない。回収と説明は異なる。 |

各JSONの検証条件には、期待結果と照合する正例、失敗・未対応・不完全を区別する反例を一つずつ置いた。状態を変え得るC17/C21の能力では、対象外の記録、別実行又は既存の確定結果に意図しない変更がない前後比較を含めた。資料の確認日はいずれも2026-12-12 JSTであり、オンライン資料に表示上の版番号がない場合はその旨を表に記した。
