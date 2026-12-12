# Phase 4.3f — 必要な資源を見積もり、顧客に価値を届けるまで

架空の相談窓口で、需要に対して月に延べ120時間の対応が必要と分かったとする。必要量を求めるのが容量計画、利用できる90時間を各業務に振り分けるのが資源配分である。差の30時間を外部に依頼するかは別の判断となる。費用実績が15万円でも、それが予算内かは対象期間と予算枠を確認するまで分からない。

以下で「顧客像資料」は英国政府 [Track 3: Ideal Customer Profile](https://www.gov.uk/government/publications/unlocking-space-for-investment-growth-hub/track-3-ideal-customer-profile)（2025-12-02公開）の「Ideal Customer Profile」と付属表を指す。顧客像の仮定は、実際の観察や反応と照合する必要がある。

調査の起点は `4696ab12c636f4caee52a7e673b035e0d4174f34`。参照日は全件2026-12-12（JST）。以下は定義の根拠と、登録した関連の向き・代替経路を示す。資料を参照しただけで実装の動作や対応範囲を認定していない。

## C07 資源・財務管理

| 能力 | 一次資料・参照箇所と採用した判断 | 関連先と使い分け |
|---|---|---|
| [C07.budget-management](../data/capabilities/C07.budget-management.json) 予算管理 | Google Cloud [Cloud Billing の予算](https://docs.cloud.google.com/billing/docs/how-to/budgets)（2026-12-10更新）予算範囲、実績と予測による通知条件。通知のみを使う場合、自動で支出が止まるとは限らない。確約額から支払いへの移行とその二重控除の防止は、ここで独自に設定した台帳の検査例である。 | `C07.cost-measurement` で得た実績や、提供された支出明細から予算との差を調べられる。 |
| [C07.capacity-planning](../data/capabilities/C07.capacity-planning.json) 容量計画 | NIST [Capacity Planning](https://csrc.nist.gov/glossary/term/capacity_planning)（用語集、版番号なし）Definitions。一定期間の予測出力から資源の必要量を求める。 | `C07.resource-allocation` に必要量を渡せる。在庫や担当者を割り当てる前にも不足量は見積もれる。 |
| [C07.cost-measurement](../data/capabilities/C07.cost-measurement.json) 費用計測 | Google Cloud [Cloud Billing reports](https://docs.cloud.google.com/billing/docs/how-to/reports)（2026-12-10更新）期間、Group by、請求額と利用時点の扱い。費目別集計と確定前の変動を区別する。 | `C12.transformation-aggregation` で利用明細をまとめるほか、専用の計測値を直接読める場合もある。 |
| [C07.environmental-impact](../data/capabilities/C07.environmental-impact.json) 環境負荷評価 | [ISO 14040:2006](https://www.iso.org/standard/37456.html) 第2版（2006年7月、Amd 1:2020、2022年確認）の公開要約。ライフサイクル評価の目的、範囲、投入・排出の整理と影響の解釈を採用。規格本文への適合判定は行わない。 | `C12.data-quality-check` で値の欠損を調べるほか、確認済みの原単位と投入量を渡される場合もある。 |
| [C07.procurement](../data/capabilities/C07.procurement.json) 調達・供給者管理 | 米国連邦調達規則 [15.304](https://www.acquisition.gov/far/subpart-15.3) と [42.1503](https://www.acquisition.gov/far/42.1503)（FAC 2026-01、2026-03-13発効）。選定前の評価要因と履行後の記録を区別する例。他の制度に適用される手続きは個別に確認する。 | `C03.requirements-structuring` で調達要件をそろえる方法と、確定済みの仕様を受け取る方法がある。 |
| [C07.resource-allocation](../data/capabilities/C07.resource-allocation.json) 資源配分 | GAO [Schedule Assessment Guide](https://www.gao.gov/assets/gao-16-89g.pdf)（GAO-16-89G、2015年）Best Practice 3「Resource Leveling」。資源の過剰な割り当てと作業時期の調整を扱う。 | `C06.scheduling` と調整する場合も、期間が確定した枠の中で資源だけを配分する場合もある。 |

## C23 市場・顧客・価値提供

| 能力 | 一次資料・参照箇所と採用した判断 | 関連先と使い分け |
|---|---|---|
| [C23.customer-engagement](../data/capabilities/C23.customer-engagement.json) 顧客関係・利用促進 | [ISO 10004:2018](https://www.iso.org/standard/71582.html) 第2版の公開要約は顧客満足の監視・測定を扱う。Mailchimp [Create a Marketing Automation Flow](https://mailchimp.com/help/create-customer-journey/)（版番号なし）「Add a trigger」と統計表示は利用状況に応じた案内の実装例。 | `C23.customer-understanding` の結果を支援内容に反映するほか、利用者から指定された日程でフォローする場合もある。 |
| [C23.customer-understanding](../data/capabilities/C23.customer-understanding.json) 顧客理解 | [顧客像資料](https://www.gov.uk/government/publications/unlocking-space-for-investment-growth-hub/track-3-ideal-customer-profile)の課題・便益と購入者の役割、英国政府 [User research in discovery](https://www.gov.uk/service-manual/user-research/user-research-in-discovery)（2016-11-18公開）「Typical user research activities」。発言と行動を照合する。 | `C03.problem-discovery` で困り事を特定するほか、既知のニーズを持つ利用者と購入者の違いを調べられる。 |
| [C23.marketing](../data/capabilities/C23.marketing.json) マーケティング施策 | 米国SBA [Manage your business](https://www.sba.gov/counseling/manage-your-business/)（Web版、版番号なし）「Marketing and sales」「Make a marketing plan」。対象・活動・費用と結果の比較を扱う。観測した売上の因果関係までは確定しない。 | `C23.value-communication` のために表現を工夫する場合と、既存の告知内容のまま媒体や時期を試す場合がある。 |
| [C23.sales-support](../data/capabilities/C23.sales-support.json) 販売支援 | [顧客像資料](https://www.gov.uk/government/publications/unlocking-space-for-investment-growth-hub/track-3-ideal-customer-profile)の購買担当者・技術担当者・利用者の区別、調達要件の項目。相手ごとの懸念や決定条件を提案準備に使う。 | `C04.value-proposition` を商談に合わせて作る場合も、既存商品の条件や質問の回答だけを整理する場合もある。 |
| [C23.segmentation](../data/capabilities/C23.segmentation.json) 顧客層分類 | [顧客像資料](https://www.gov.uk/government/publications/unlocking-space-for-investment-growth-hub/track-3-ideal-customer-profile)のセグメント分けとテンプレート。規模や必要条件を区分に使う事例であり、どの項目を使ってよいかは対象と目的に依存する。 | `C01.market-research` から市場全体を捉えられる。既存顧客の利用目的だけでも区分できる。 |
| [C23.value-communication](../data/capabilities/C23.value-communication.json) 価値伝達 | [顧客像資料](https://www.gov.uk/government/publications/unlocking-space-for-investment-growth-hub/track-3-ideal-customer-profile)の課題と便益の説明、意思決定者別の関心。提案の内容を相手に合わせて伝え直す段階を扱う。 | `C23.segmentation` で層ごとに表現を変えるほか、ひとりの受け手の関心に合わせて説明することもできる。 |

顧客への案内を用意することと、実際に送る許可を得ることは別に扱う。模擬データの検査だけで購入、発注、案内送信を正当化しない。上記は併用例で、無条件の前提は登録していない。
