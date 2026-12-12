# Codex 接続確認 — 2026-12-12（JST）

同日に2つの版を確認した。以下の数値は各確認時点の記録である。[現在の計画と進捗](../ROADMAP.md) · [接続を再確認する手順](codex-qualification.md)

## 第3回の対応付け後

14時台に [320e71a](https://github.com/ludi-uni/ai-capability-map/commit/320e71ac4ae929aec920631c72597be3f898d3ce) を対象に、Windows、Codex CLI 0.174.0、Python 3.12.15、MCP Python SDK 2.3.0 で確認した。

| 確認対象 | 判定 | 観測結果 |
|---|---|---|
| 新規のCodex app-server | PASS | [一時設定での接続試験](../tests/codex_smoke.py)で4ツールを検出。`C` の全ページと複合検索6件を同じ版のCLIと照合し、代表的な詳細・関連も確認した。 |
| 新規のローカルMCP | PASS | SDKで別途、上位領域を含む189件の詳細と関連、127手段からの逆引き、評価166件の絞り込みを照合した。 |
| 更新前から稼働していたデスクトップ接続 | PARTIAL | `C` の全189件のIDと順序は一致。詳細定義は12件、関連は20件、評価は17件で、対象版の166件・229件・166件と差があった。 |

| `search_capabilities` の検索語 | 新規接続とCLI | 既存接続 |
|---|---|---|
| `OCR Tesseract` | `C11.text-recognition` と Tesseract OCR | 0件 |
| `WBS NASA` | `C06.task-decomposition` と NASAの手順書 | 0件 |
| `Gherkin 試験設計` | `C13.test-design` と Gherkinの記述ガイド | 0件 |
| `C10.browser-operation` | Playwrightの対応例 | Playwrightの対応例 |

既存接続の `C` を25件ずつ8ページ取得した。返った内容と順序は [b9bfa97](https://github.com/ludi-uni/ai-capability-map/commit/b9bfa97b558799d972a059067c433952009b084d) のCLI出力と全件一致した。これは応答内容を比較した結果で、起動中のプロセスのコミットIDは特定していない。

既存接続を再起動した後の再照合は未実施。公開されたWeb版や新規接続の検査が合格しても、別の接続への反映状況はその接続で確認する必要がある。すべての試験で、カタログに登録された候補そのものの動作や利用環境への適合性は検証していない。

## 同日先行の確認記録

対象は [e9c805282c0477774844f507f5ded4ad7db58834](https://github.com/ludi-uni/ai-capability-map/commit/e9c805282c0477774844f507f5ded4ad7db58834)。Windows、Codex CLI 0.174.0、Python 3.12.15、MCP Python SDK 2.3.0 を使用した。

| 確認対象 | 判定 | 確認できたこと |
|---|---|---|
| 新規に起動した Codex app-server | PASS | カタログ用の4ツールを検出し、検索、詳細、関連、ページ送りを確認した。 |
| 更新前から稼働するデスクトップ接続 | PARTIAL | 一部の詳細とページ送りは一致したが、複合検索と新しい定義・関連が反映されていなかった。読み込んだコミットは特定できていない。 |

### 新規接続での照合

対象コミットから `data/`、`scripts/`、`requirements-mcp.txt` を一時ディレクトリに展開した。別の一時 `CODEX_HOME` に `capability-map` だけを設定し、キャッシュ済みの依存関係を使ってサーバーを起動した。Codex の [app-server](https://developers.openai.com/codex/app-server/) とは標準入出力で通信した。読み取り専用の一時スレッドで `mcpServerStatus/list` と `mcpServer/tool/call` を使用し、モデルへの依頼は送信していない。

| 検査 | 観測結果 |
|---|---|
| `search_capabilities` | 下表の複合検索3件はそれぞれ1件。構造化された結果全体が同じコミットの CLI JSON と一致。 |
| `get_capability` | 189件の能力レコードと付随する評価を照合。うち53件に詳細定義がある。 |
| `get_capability_relations` | 189件について親・子・関連・前提・両種の逆引きを元のレコードと照合。正方向の関連は89件。 |
| `get_enabler` | 16件の手段から対応する評価IDを逆引きして照合。 |
| 絞り込み | 17件の評価を能力IDと手段IDで検索し、E1以上かつ未検証で該当、E2以上で0件。 |
| ページ送り | `C10` を `limit=2` で検索。オフセット0、2、4、6、8で10件を取得し、最終ページの `next_offset` は `null`。連結結果が CLI と一致。 |
| 該当なし | `no-such-capability-9f44` の検索は0件。詳細3ツールへの未登録IDはすべて `found=false`、`result=null`。 |

### 既存のデスクトップ接続との比較

既存接続では Codex に登録された MCP ツールをそのまま呼び出した。比較基準には同じ作業ディレクトリの CLI 出力を使用した。

| 検索語 | 新規接続および CLI | 既存接続 |
|---|---|---|
| `Qdrant ベクトル検索` | `C02.semantic-search`、`enabler.qdrant.qdrant` | 0件 |
| `Playwright ブラウザ` | `C10.browser-operation`、`enabler.microsoft.playwright` | 0件 |
| `Git 差分` | `C19.diff-retrieval`、`enabler.git.git` | 0件 |

既存接続でも `C10.browser-operation` の検索と詳細は CLI の記録と一致した。Playwright の能力対応の根拠は E1、動作結果は `not_tested`、対象版は `null`。条件は公開資料の確認のみで、実行試験や版の固定は行われていない。

一方、`C10` の検索は10件のIDと順序が一致しても、API操作、データベース操作、実行環境の構築・初期化、GUI操作、ネットワーク操作の5件で内容が異なった。`C21.retry-control` には説明がなく、`C13.test-design` の `related` も空だった。同じ応答形式やIDを返せるだけでは更新の反映を判断できない。

#### 既存接続の全件再確認

2026-12-12 12時台（JST）に、デスクトップ接続の `search_capabilities` を `query="C"`、`limit=25` で呼び出した。オフセット0から175まで8ページを連結し、重複のない189件を取得した。2つのコミットを別々に一時展開し、各版の `python scripts/search.py C --format json` の結果と比較した。

| 比較先 | 並び順とID | 内容の異なる能力レコード | 対応手段・評価・証拠を含む `matches` の差 |
|---|---|---:|---:|
| [b9bfa97](https://github.com/ludi-uni/ai-capability-map/commit/b9bfa97b558799d972a059067c433952009b084d) | 全件一致 | 0件 | 0件 |
| [e9c8052](https://github.com/ludi-uni/ai-capability-map/commit/e9c805282c0477774844f507f5ded4ad7db58834) | 全件一致 | 41件 | 0件 |

既存接続は詳細12件・関連20件、比較時点の公開版（`e9c8052`）は詳細53件・関連89件だった。これは取得できたデータの比較であり、起動中のサーバーのコミットIDを直接読み取った結果ではない。既存接続での複合検索3件は引き続き0件で、別途起動したCodexの接続テストは合格した。

### 再確認と限界

[接続確認手順](codex-qualification.md) の `python tests/codex_smoke.py` は、現在の Python 環境からサーバーを起動し、全件の検索結果と代表的な詳細・関連を再検査する。各IDの詳細と関係の全件照合は今回別途実施した。更新前の [b9bfa97](https://github.com/ludi-uni/ai-capability-map/commit/b9bfa97b558799d972a059067c433952009b084d) に同じテストを適用すると、Playwright の複合検索で期待した組み合わせが得られず失敗した。対象コミットでは合格した。

一時コピーで `C21.retry-control` の定義だけを [d861060](https://github.com/ludi-uni/ai-capability-map/commit/d861060e875e3800552504855f3535c4db020515) の状態に戻し、データだけが古いケースも調べた。複合検索が正しくても、説明が欠けていることをテストが検出した。元の作業ディレクトリのカタログは変更していない。

既存接続には、[デスクトップの MCP 設定](https://learn.chatgpt.com/docs/extend/mcp?surface=cli)から再起動した後に同じ検索と詳細を確認する作業が残る。別プロセスの合格を既存接続の合格として扱わない。今回の検査は登録ツール自体の実行性能、クライアントの自律的なツール選択、OSによる隔離、他システムへの導入可否を判定していない。
