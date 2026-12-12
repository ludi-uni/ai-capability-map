# Phase 4.3f — 許可範囲と確認できた事実を区別する

共有予定の資料に個人別の情報が含まれていた場合を考える。利用目的に合わせて必要な情報を選ぶこと、承認のない外部公開を止めること、誤って共有された後に影響の拡大を抑えることは、それぞれ判断する時点と完了条件が異なる。以下の例は架空の記録を使う机上確認である。

調査の起点は `4696ab12c636f4caee52a7e673b035e0d4174f34`。参照日は全件2026-12-12（JST）。以下は定義の根拠と、登録した関連の向き・代替経路を示す。資料を参照しただけで実装の動作や対応範囲を認定していない。

## C22 安全・セキュリティ

| 能力 | 一次資料・参照箇所と採用した判断 | 関連先と使い分け |
|---|---|---|
| [C22.incident-containment](../data/capabilities/C22.incident-containment.json) インシデント封じ込め | NIST [Cybersecurity Framework 2.0](https://doi.org/10.6028/NIST.CSWP.29)（2024-02-26）RS.MI-01 と RS.MI-02。封じ込めと根絶を区別した。業務文書の誤更新を題材にした検査は、影響範囲を抑えるという考え方を本カタログで応用したもの。 | `C15.recovery` で機能を回復する前に、影響を抑えた範囲を確かめる作業だけを担当できる。 |
| [C22.privacy-protection](../data/capabilities/C22.privacy-protection.json) プライバシー保護 | W3C [Privacy Principles](https://www.w3.org/TR/2025/STMT-privacy-principles-20250515/)（2025-05-15 Statement）§2.2 と §2.10。データの最小化と利用目的の範囲を判断に用いる。法域ごとの義務は個別に確認する。 | `C02.long-term-memory` で保存済みの情報を扱うほか、長期保存しない一回の集計でも対象を絞る必要がある。 |
| [C22.secret-management](../data/capabilities/C22.secret-management.json) 秘密情報管理 | OWASP [Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)（Web版、節内に版番号なし）§2.7 Secret Lifecycle。内容を出力せずに管理対象の有効状態を扱う例。 | `C22.authentication-authorization` の判定と結び付ける場合も、既存の権限情報を受け取り台帳の期限だけを点検する場合もある。 |
| [C22.unsafe-operation-prevention](../data/capabilities/C22.unsafe-operation-prevention.json) 危険操作防止 | [Model Context Protocol 2025-06-18](https://modelcontextprotocol.io/specification/2025-06-18/server/tools) Tools「User Interaction Model」「Security Considerations」。アクセス制御と人による確認を組み合わせる例。操作の影響が不明な場合や確認後に対象が変わった場合の保留は本カタログ独自の試験条件。 | `C17.approval-management` の記録で範囲を照合できる。明示的に禁止された操作は承認を取り付けることなく中止できる。 |
| [C22.vulnerability-scanning](../data/capabilities/C22.vulnerability-scanning.json) 脆弱性検査 | NIST [Cybersecurity Framework 2.0](https://doi.org/10.6028/NIST.CSWP.29)（2024-02-26）ID.RA-01。指摘の確認と記録を扱う。ここでの検証は架空の識別子の照合と模擬報告の網羅範囲に限る。実環境の検査能力は判定しない。 | `C17.risk-management` の判断材料にできる。報告と管理台帳との対応付けだけなら、対策やリスク受容の決定は不要。 |

今回の5件は関連先を常に実行する必要があるとは判断せず、必須の前提としては登録していない。定義や確認例は操作の許可を与えない。実データや秘密情報を使った試験、実環境での検査、設定変更は行っていない。
