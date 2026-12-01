# Catalog pilot (2026-12-02)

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
