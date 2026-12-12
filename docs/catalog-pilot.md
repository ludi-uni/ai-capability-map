# Catalog pilot (2026-12-02)

> 最初の3件と、その後の2件の試行を順に記録した。初回に見つかった根拠の参照方法は下記の第2回で修正済み。現在の仕様は[データモデル](data-model.md)、後続の検証は[実装と検証の履歴](implementation-history.md)を参照。

Phase 0の評価尺度の試行。Playwright、Git、ngspiceの3件について公式ドキュメントを参照し、能力との対応および根拠を記録した。評価はE1のみ、実行結果はnot_tested。バージョン・ライセンス・安全性は未確認。外部文書の転載は行わず、参照と独自の要約のみ。数値は文書に基づく暫定判定であり、性能・品質・安全性の測定ではない。

| Enabler | Capability | Rated axes |
|---|---|---|
| Playwright | C10.browser-operation | A01, A02 |
| Git | C19.diff-retrieval | A01, A02 |
| ngspice | C08.simulation (D03.circuit-pcb) | A01, A03 |

各軸の証拠を分離し、未確認の軸はunknown。運用特性はO01のみ。ツールのライセンスと参照資料のライセンスを同一視しない。正式なライセンス付与は未実施。

## Findings

- 3件とも既存能力IDに対応付け可能。
- 評価対象能力・証拠の対象・版・条件の一致を検証できるデータ形式となった。
- 分野横断性が明確なGitはcross-domain、回路解析はspecific、Playwrightは適用範囲未精査のためunknown。
- 現行スキーマでは能力との対応そのものの証拠をAssessmentから直接参照する独立フィールドがない。今回は数値評価の根拠で対応を説明し、今後E0候補等も扱う際に再検討する。
- 実行試験、評価者間一致、非実行型Enablerの試行は未実施。

CIのpush実行結果は既存コネクターで取得できなかったため、本変更はPRとして提出し、CIの成功を確認するまでマージしない。

## Second pilot and correction (2026-12-02)

RFC 9110 (knowledge) と NIST AI RMF (procedure) を追加。静的な参照資料として評価し、実行特性の一部を理由付きN/A、残りをunknownとした。Skillsパッケージそのものの評価は未実施。5件すべてに独立したcapability-support証拠を追加し、Assessmentのsupport_evidence_idsを必須化した。E0は候補の根拠であり、機能確認済みを意味しない。既存3件の公式URLも再確認した。文献・手順の権利は未確定のためreference-only。初回CI Run #3は成功。変更後のCIは未確認。
