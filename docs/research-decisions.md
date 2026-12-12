# Phase 0 — Research decisions (2026-12-01)

> 初期設計時の判断記録。下記のライセンス案は採用していない。現在の条件は[ライセンス方針](licensing-policy.md)、調査の進捗は[ロードマップ](../ROADMAP.md)を参照。

## Decision

代表項目の照合を初期分類の設計根拠として採用し、全項目照合は初期公開の必須条件から外す。v0.3の23領域を暫定採用し、下位能力と実際の補強手段を対応付けながら分類を改善する。網羅性の証明ではない。

## Research synthesis

| Reference | Importance (1–5) | Design contribution | Use policy |
|---|---:|---|---|
| NASA Systems Engineering | 5 | 設計・統合・検証・要求追跡 | 参考、資料別権利確認 |
| OSWorld / METR | 5 | 実作業成功率、状態維持、長時間遂行 | 参考、データ別条件確認 |
| O*NET | 4 | 分野横断能力、物理操作 | CC BY 4.0対象データは利用候補、例外確認 |
| ESCO | 4 | 下位能力・専門分野 | 帰属・改変明示等の条件確認後に利用候補 |
| NIST AI RMF | 4 | 安全、統制、リスク | 参考、資料別権利確認 |
| SFIA | 3 | 能力と責任・自律性の分離 | 参考のみ、分類データの転載・翻訳・再配布を避ける |
| SWEBOK | 3 | 構成管理、知識と能力の分離 | 参考のみ、本文等の転載を避ける |
| IPA iCD | 3 | タスクとスキルの分離 | 参考のみ、利用条件未確定 |
| IPA DSS | 2 | デジタル分野の補完 | 参考のみ、利用条件未確定 |

重要度は本プロジェクトへの関連性、独自性への寄与、公開データとしての扱いやすさを基にした暫定的な独自評価。各体系の品質を評価したものではない。

| Research activity | Importance (1–5) | Decision |
|---|---:|---|
| 方法論の横断調査 | 5 | 一次調査を活用 |
| 代表項目照合 | 4 | 初期設計には概ね十分 |
| 全項目照合 | 2 | 初期公開では省略、必要時に再開 |
| AI固有能力・制約 | 5 | 継続調査 |
| 補強手段の実現性 | 5 | 次の主軸 |
| 専門分野別能力 | 4 | 段階的拡張 |
| ライセンス確認 | 5 | 外部データ取り込み前に必須 |

## Gap analysis

- C23 市場・顧客・価値提供を追加。技術的納品（C14）と区別する。
- 戦略・事業価値（C05/C06/C12）、調達（C07）、契約・法令・知財（C17）、教育・知識移転（C16）、アクセシビリティ（C08/C13）、持続可能性（C07/C17）、要求追跡（C03/C19）、プロセス改善（C06/C18）、物理的製造・操作・観測（C09/C10/C11）を下位能力候補に含める。
- Knowledgeを独立した概念とし、Toolをより広いEnablerに拡張する。

## Licensing proposal — not adopted

コード・CI・API・MCPはApache-2.0、独自の分類・評価データ・文書はCC BY 4.0を候補とする。正式採用は別途決定する。現時点でLICENSEは付与しない。

外部資料は原則として参考文献に留め、独自の定義を作る。外部データを取り込む場合は、取得元URL、版、ライセンス識別子、帰属表示、変更有無、再配布条件、確認日を記録する。条件が不明なものは公開データに取り込まない。将来CIでこれを検査する。外部データには元の条件を維持する。

## Reference entry points

- https://sfia-online.org/en/sfia-9/skills
- https://sfia-online.org/
- https://www.computer.org/education/bodies-of-knowledge/software-engineering/topics
- https://www.ipa.go.jp/archive/jinzai/skill-standard/icd/about.html
- https://www.ipa.go.jp/jinzai/skill-standard/dss/download.html
- https://www.onetcenter.org/content.html
- https://www.onetcenter.org/database.html
- https://esco.ec.europa.eu/
- https://www.nasa.gov/reference/systems-engineering-handbook/
- https://os-world.github.io/
- https://metr.org/time-horizons/
- https://www.nist.gov/itl/ai-risk-management-framework

この文書は会話内で合意した調査結果・判断の要約。今回の保存作業では公式資料のリンクや利用規約を独立に再検証していない。厳密な権利判断や全項目照合は未実施であり、外部データの再配布許可を保証しない。現時点で外部分類データ自体は取り込まない。

## Superseding decision (2026-12-02)

以前の分割ライセンス案は撤回し、独自成果物はApache-2.0に統一する。第三者資料は別条件。[Licensing policy](licensing-policy.md) を参照。
