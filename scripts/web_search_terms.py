"""Curated discovery vocabulary shared by Web, CLI and MCP.

Aliases are search hints, not evidence of capability support.
Keys use exact Japanese taxonomy names; no fuzzy inference is performed.
"""

ALIASES = {
    "ブラウザ操作": ("Web操作", "ウェブ操作", "browser automation", "Webサイトを操作", "クリック", "フォーム入力"),
    "文書取り込み": ("PDF", "PDFを読む", "文書を読む", "document ingestion", "ファイルを読み込む"),
    "文書・文字認識": ("OCR", "画像の文字", "スキャン文書", "PDF"),
    "外部情報検索": ("Web検索", "ウェブ検索", "ネット検索", "インターネット検索"),
    "意味検索": ("semantic search", "vector search", "vector-search", "ベクトル検索", "類似検索", "RAG", "埋め込み", "embedding"),
    "要求抽出": ("要件定義", "要件抽出", "要求の聞き取り", "requirements elicitation"),
    "要求構造化": ("要件定義", "要件整理", "要求整理"),
    "成功条件定義": ("受入基準", "受け入れ基準", "完了条件", "acceptance criteria"),
    "要求追跡": ("要件トレーサビリティ", "要求トレーサビリティ", "requirements traceability"),
    "タスク分解": ("WBS", "作業分解", "work breakdown structure"),
    "工数見積もり": ("工数見積り", "工数見積", "人日"),
    "工程計画": ("ガントチャート", "スケジュール作成", "日程計画"),
    "進捗追跡": ("進捗管理", "進捗確認"),
    "再計画": ("リスケ", "日程の見直し", "計画の見直し"),
    "データ形式変換": ("ファイル変換", "フォーマット変換", "PDF変換", "形式変換"),
    "差分取得": ("diff", "差分確認", "変更比較"),
    "版管理": ("version control", "Git", "バージョン管理"),
    "シミュレーション": ("simulation", "動作シミュレーション", "回路シミュレーション"),
    "コード生成・編集": ("プログラミング", "コーディング", "code generation"),
    "音声認識": ("ASR", "speech recognition", "音声文字起こし"),
    "音声生成・編集": ("TTS", "音声合成", "読み上げ"),
    "画像生成・編集": ("画像生成", "image generation", "画像編集"),
    "3Dモデル制作": ("3Dモデリング", "3Dモデルを作る"),
    "文献・論文探索": ("論文検索", "文献検索", "paper search"),
    "脆弱性検査": ("脆弱性スキャン", "vulnerability scan"),
    "隔離実行": ("sandbox", "サンドボックス", "隔離環境"),
    "データ可視化": ("グラフ", "チャート", "visualization"),
}


def aliases_for(capability):
    return list(ALIASES.get(capability["name"]["ja"], ()))
