# Phase 4.3f — 成果物の提供、運用、システム統合

開始点は `4696ab1`。2026-12-12 JST に公開一次資料を確認し、以下の14件だけを補完した。資料は能力の定義境界の根拠であり、実装、対応製品、性能を保証するものではない。

| 能力 | 資料（版又はオンライン状態）・確認節 | 限定した使い方 |
|---|---|---|
| [成果物出力](../data/capabilities/C14.artifact-export.json) | [LibreOffice 26.8 Help](https://help.libreoffice.org/latest/en-US/text/shared/01/ref_pdf_export.html)「Export as PDF」、[OCI Image Layout v1.1.1](https://github.com/opencontainers/image-spec/blob/v1.1.1/image-layout.md#content)「Content」 | 指定範囲の書き出しと、保存した構成・内容の識別を分けた。ファイルがあるだけで出力完了とは判断しない。 |
| [納品確認](../data/capabilities/C14.delivery-confirmation.json) | [Digital Europe Programme PSI, Version 1.0](https://ec.europa.eu/info/funding-tenders/opportunities/docs/2021-2027/digital/guidance/psi_dep_en.pdf#page=24) §4.8.2 第13–16段落（p.24） | 受領証明と未達時の追跡を例に、送信と受領確認を分離した。一般の納品手段の法的効力は扱わない。 |
| [デプロイ](../data/capabilities/C14.deployment.json) | [Kubernetes Documentation（閲覧時 v1.37）](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) “Deployments”, “Use Case”、2026-12-12 JST確認 | 望む状態への制御された反映と状態確認を例にした。特定のオーケストレーターの利用は前提にしない。 |
| [データ・システム移行](../data/capabilities/C14.migration.json) | [AWS DMS data validation](https://docs.aws.amazon.com/dms/latest/userguide/CHAP_Validating.html) 冒頭と「Replication task statistics」（オンライン版、版番号なし）、[NASA Systems Engineering Handbook Rev 2](https://www.nasa.gov/reference/5-5-product-transition/) §5.5 | 移行先と移行元のデータ照合、検証待ちと失敗の区別、利用環境の移行を扱う。全システムの互換性を保証しない。 |
| [公開・配布](../data/capabilities/C14.publication.json) | [OCI Distribution Specification v1.1.0](https://github.com/opencontainers/distribution-spec/blob/v1.1.0/spec.md#push)「Push」「Pushing Manifests」「Pull」 | 成果物を登録し、取得できる状態にする例。公開先への反映と受け手による受領を区別する。 |
| [バックアップ](../data/capabilities/C15.backup.json) | [NIST SP 800-34 Rev. 1](https://nvlpubs.nist.gov/nistpubs/legacy/sp/nistspecialpublication800-34r1.pdf#page=58) §5.1.2、2010年、2026-12-12 JST確認 | 復旧目的の複製、全体・増分取得、保存条件を根拠にした。複製が復旧試験済みであるとはしない。 |
| [障害診断](../data/capabilities/C15.fault-diagnosis.json) | [NIST Automated Fault Detection and Diagnostics](https://www.nist.gov/programs-projects/automated-fault-detection-and-diagnostics-mechanical-services-commercial-buildings) “Project Description”, Web版、版番号なし、2026-12-12 JST確認 | 観測から根本原因候補を示す診断例を使った。候補が原因確定又は自動修復を意味するものではない。 |
| [更新・保守](../data/capabilities/C15.maintenance.json) | [NIST CSRC Maintenance glossary](https://csrc.nist.gov/glossary/term/maintenance) definition citing SP 800-82r3、Web版、版番号なし、2026-12-12 JST確認 | 故障予防又は運転能力の回復という境界を採用した。更新方針や特定の修正方法は含めない。 |
| [稼働監視](../data/capabilities/C15.monitoring.json) | Google [Site Reliability Engineering](https://sre.google/sre-book/monitoring-distributed-systems/)（2016年、第6章「Monitoring Distributed Systems」、Definitions） | 状態の継続的な収集と集約を採用し、欠測と実際の逸脱を区別した。原因の診断や是正は別に扱う。 |
| [性能最適化](../data/capabilities/C15.optimization.json) | AWS Well-Architected [PERF01-BP06](https://docs.aws.amazon.com/wellarchitected/latest/performance-efficiency-pillar/perf_architecture_use_benchmarking.html)「Implementation guidance」（オンライン版、版番号なし） | 基準値、負荷シナリオ、測定指標を定め、設定を調整して再度検査する。改善の保証や唯一の最適値は想定しない。 |
| [障害復旧](../data/capabilities/C15.recovery.json) | [NIST SP 800-34 Rev. 1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final) abstract and §3.4、2010年、2026-12-12 JST確認 | 中断後にシステム・運用・データを回復する戦略を根拠にした。個々の復旧手段や目標時間は定義しない。 |
| [サービス廃止](../data/capabilities/C15.retirement.json) | 英国政府 [Retiring your service](https://www.gov.uk/service-manual/agile-delivery/retiring-your-service)（2025-08-26更新）「Consider user needs」「Telling your users」「Protecting information」 | 利用者の移行、通知、情報の扱いを終了の条件に含めた。個別の保存期間や法的義務は別途確認する。 |
| [コンポーネント統合](../data/capabilities/C20.component-integration.json) | NASA [Systems Engineering Handbook Rev 2](https://www.nasa.gov/reference/5-2-product-integration/) §5.2.1.1–5.2.1.3 | 構成要素を組み合わせ、境界での受け渡しと統合結果を確認する。特定の接続方式には限定しない。 |
| [複数システム連携](../data/capabilities/C20.system-integration.json) | NASA [Systems Engineering Handbook Rev 2](https://www.nasa.gov/reference/system-engineering-handbook-appendix/) Appendix H、H.1–H.2、[§5.2 Product Integration](https://www.nasa.gov/reference/5-2-product-integration/) | 外部システムを含む統合計画から、独立した対象間での受け渡しとその確認を扱う。失敗箇所の記録は本カタログの検証条件。 |

## 関係の判断

`requires_ids` は全14件で空配列とした。あらかじめ渡された成果物・復旧資源・接続済み経路を利用する代替経路があり、列挙能力が常に必要とはいえないためである。`related_ids` は既に補完済みの能力、又はこの14件内だけへ一方向に設定した。逆向きの同じ関係は追加していない。

| 能力 | 登録した関係と理由 | 代替経路・識別例 |
|---|---|---|
| C14.artifact-export | 配布するファイル一式を `C14.packaging` でまとめ、`C19.artifact-provenance` で出力物と作成記録を対応付けられる。 | 既に指定された単一ファイルはパッケージ化せず出力できる。書き出し先に同内容があるかの確認は出力そのものではない。 |
| C14.delivery-confirmation | `C14.publication` で提供した版と受領記録を照合し、`C13.validation` で受け手の条件に合うかを調べられる。 | 私的な引き渡し記録でも確認できる。送信要求の成功と受領記録は異なる。 |
| C14.deployment | `C10.environment-initialization` で反映先を用意し、`C15.monitoring` で反映後の稼働を確かめられる。 | 用意済み環境なら初期化なしで反映できる。設定を保存するだけでは反映ではない。 |
| C14.migration | `C15.backup` で移行前の控えを作り、`C20.format-conversion` で移行先の表現に合わせられる。 | 元と先が同形式なら変換なしで移せる。コピーだけで関係・権限が失われれば移行は未完である。 |
| C14.publication | `C14.packaging` で配布単位を作り、`C19.artifact-provenance` で公開した版の由来をたどれる。 | 単一の既存成果物をそのまま公開できる。格納しただけで対象者が利用できなければ公開ではない。 |
| C15.backup | `C19.artifact-provenance` に複製の由来を残し、`C19.state-restoration` で保存した状態に戻せる。 | 保存対象と時点が指定されれば、詳細な作成履歴の管理や復元そのものを別工程にできる。同期複製を見つけても復旧用時点が不明ならバックアップ確認には足りない。 |
| C15.fault-diagnosis | `C15.monitoring` の観測記録を使い、`C13.dynamic-testing` で異常が生じる条件を絞り込める。 | 利用者報告だけでも診断できる。監視の閾値逸脱は原因を示さない。 |
| C15.maintenance | `C19.change-tracking` で更新内容を追跡し、`C13.validation` で更新後も目的を満たすかを確かめられる。 | 対象版と変更条件が与えられれば、変更履歴の調査を別途行わずに更新できる。更新日だけでは保守の成功は判断できない。 |
| C15.monitoring | `C11.system-state-observation` の値を継続的に収集したり、`C13.dynamic-testing` の試験を定期的に行って変化を捉えたりできる。 | 既存の時系列記録だけを使って継続判定することもできる。監視値の収集不能は対象故障と区別する。 |
| C15.optimization | `C12.statistical-analysis` で性能値のばらつきを調べ、`C13.validation` で対象が利用条件を満たすかを確かめられる。 | 一回の決定的測定では統計処理なしで比較できる。速くなっても正確さが下がれば採用できない。 |
| C15.recovery | `C19.state-restoration` で保存状態に戻す方法や、`C14.deployment` で動作する版を再配置する方法がある。 | 手作業で機能を再開できる場合は配置なしで復旧できる。応答再開とデータ整合は別の確認対象である。 |
| C15.retirement | `C14.migration` で後継へ情報を移し、`C19.artifact-provenance` で保存した記録と廃止対象を結び付けられる。 | 保存のみで移行しない廃止もある。利用停止だけで依存先が残れば完了ではない。 |
| C20.component-integration | `C20.interface-conformance` で境界の仕様を照合し、`C13.dynamic-testing` で接続後の動作を確かめられる。 | 仕様済みの組合せでも統合できる。個別試験の成功は境界の成功を示さない。 |
| C20.system-integration | `C20.component-integration` で各システムの内部を構成し、`C20.protocol-connection` でシステム間の通信を確立できる。 | 共有済みデータを読む一方向連携は通信接続を新設せず可能。通信成功だけで横断処理の整合は確定しない。 |

各定義の検証条件は、既知の期待値との正の照合と、未対応・部分失敗を区別する反例を一組ずつ含めた。状態を変更し得る能力では、影響外の対象又は元状態に意図しない変更がない前後比較を明記した。
