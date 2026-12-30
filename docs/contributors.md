# 貢献者クレジット

候補の提案、調査、実測などでカタログに貢献した人を、希望した場合にだけ名前で記録する。

## 置き場

評価レコード（`data/assessments/`）の任意フィールド `contributors` に書く。評価は「誰が、どの版を、どんな条件で確認したか」の記録であり、貢献はその評価に紐づくためである。手段（Enabler）や出典（Source）に書くと、ツールの作者や出典の発行者と混同される。

```json
"contributors": [
  {
    "display_name": "めい",
    "github_username": null,
    "contribution": "候補の提案と実測"
  }
]
```

- `display_name`（必須）: 掲載を希望する表示名。
- `github_username`（任意）: GitHubユーザー名。なければ `null` 又は省略する。
- `contribution`（任意）: 何をしたかの短い説明。

## 運用ルール

- 掲載は本人の希望がある場合のみ。希望がなければフィールド自体を書かない（匿名が既定）。
- フィールドは任意であり、既存レコードは変更不要（後方互換）。スキーマは [assessment.schema.json](../schemas/assessment.schema.json) を参照。
- 本人から削除や表示名変更の希望があれば、その評価レコードから速やかに反映する。
- クレジットは評価内容の正しさを保証するものではなく、根拠の強さ（E水準）や試験結果とは独立である。

## 現在の掲載

- めい — OpenLive2D-Lite SDK の候補提案と実測（[評価レコード](../data/assessments/assessment.u3933.open-live2d-lite.avatar2026.c09.avatar-animation.json)）
