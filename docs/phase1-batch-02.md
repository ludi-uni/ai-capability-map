# Phase 1.1 — Batch 02

2026-12-02 JST に確認。これまで対応手段を記録していなかった能力から、開発・データ処理・画像編集で使う6件を選んだ。Git は既存の Enabler に版管理の評価を追加し、残り5つは新規登録した。

| 候補 | 能力 | 確認した操作と範囲 | 出典 |
|---|---|---|---|
| Git | `C19.version-control` | ファイルの変更をコミットとして記録し、ブランチを作成して履歴を参照できる。 ローカルリポジトリでのコミット・ブランチ・履歴参照に限る。 | [公式資料](https://git-scm.com/docs/user-manual) · [ライセンス原文](https://github.com/git/git/blob/566b6997dd4710b625c0882cf10a7443bf52d183/COPYING) |
| pytest | `C13.dynamic-testing` | Python のテスト関数を検出・実行し、アサーション結果を報告できる。 テストと対象コードが用意された Python 環境での実行に限る。 | [公式資料](https://docs.pytest.org/en/stable/getting-started.html) · [ライセンス原文](https://github.com/pytest-dev/pytest/blob/f0b067d1921ab1fcb96aa484aa9ce0574e1fe8c0/LICENSE) |
| jsonschema | `C13.validation` | Python API でデータのインスタンスを JSON Schema と照合し、不適合を例外で報告できる。 指定したスキーマへの適合性に限る。 | [公式資料](https://python-jsonschema.readthedocs.io/en/latest/api/jsonschema/validators/#jsonschema.validators.validate) · [ライセンス原文](https://github.com/python-jsonschema/jsonschema/blob/64b62de5df4ec52d7679c770427329e86a22c395/COPYING) |
| PostgreSQL | `C10.database-operation` | psql から接続先の PostgreSQL に SQL を送り、結果を取得できる。 動作中の PostgreSQL サーバーへの接続と適切な権限が必要。 | [公式資料](https://www.postgresql.org/docs/19/app-psql.html) · [ライセンス原文](https://github.com/postgres/postgres/blob/dc168a83874fbf5cee4afb76a623e1349a539724/COPYRIGHT) |
| ImageMagick | `C09.image-editing` | magick のコマンドラインオプションで既存画像を指定領域で切り抜き、指定寸法に変更できる。 既存画像の切り抜き・リサイズに限る。 | [公式資料](https://imagemagick.org/command-line-options/) · [ライセンス原文](https://github.com/ImageMagick/ImageMagick/blob/948c28f6dfc9cfa6788d4b8cfe1a42b195189b67/LICENSE) |
| Ninja | `C14.build` | build.ninja の依存関係を読み、更新が必要なターゲットを構築できる。 用意済みのビルド定義と必要なコンパイラーなどの実行環境が前提。 | [公式資料](https://ninja-build.org/manual.html) · [ライセンス原文](https://github.com/ninja-build/ninja/blob/2777a9dfe96769fc7ef3884922f84ded6690ca29/COPYING) |

## 確認状況

全6件で、対象操作を公式資料から確認し、実装本体のライセンス原文を確認した。出典の使い方は参照のみ。配布物に同梱される依存・プラグインの条件、バージョン別の公開アドバイザリ、実行結果は未確認。Tier 1 は部分確認、証拠水準は E1 とした。

公開の GitHub リポジトリ情報では全6件が archived=false、disabled=false だった。PostgreSQL の行は [GitHub ミラー](https://wiki.postgresql.org/wiki/Working_with_Git) を指す。最終 push はリポジトリの更新日時で、サポート状況は未評価。

| リポジトリ | GitHub ID | 最終 push（UTC） |
|---|---:|---|
| [git/git](https://api.github.com/repos/git/git) | 36502 | 2026-11-30T16:49:03Z |
| [pytest-dev/pytest](https://api.github.com/repos/pytest-dev/pytest) | 37489525 | 2026-11-30T22:58:15Z |
| [python-jsonschema/jsonschema](https://api.github.com/repos/python-jsonschema/jsonschema) | 3072629 | 2026-11-30T09:38:44Z |
| [postgres/postgres](https://api.github.com/repos/postgres/postgres) | 927442 | 2026-12-01T22:19:24Z |
| [ImageMagick/ImageMagick](https://api.github.com/repos/ImageMagick/ImageMagick) | 35780977 | 2026-12-02T03:17:39Z |
| [ninja-build/ninja](https://api.github.com/repos/ninja-build/ninja) | 1335132 | 2026-11-28T17:30:43Z |

この差分を含むカタログは Enabler 16件、文書による対応を記録した一般能力17 / 166件。追加6能力に実行による検証記録はない。
