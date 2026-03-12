# Real-time Slides

音声からリアルタイムにスライドを生成するツール。Groq STT/LLM + fal.ai FLUX.2 + Marp の組み合わせで、話しながらスライドが自動更新されます。

## 特徴

- 🎤 **リアルタイム音声認識**: Groq Whisperで超高速STT（5秒チャンク）
- 🧠 **LLMによるスライド生成**: Llama 3.3 70Bで発言から最適なスライド構成を生成
- 🎨 **画像生成**: FLUX.2で高品質な画像を1〜2秒で生成
- 📊 **Marpテンプレート対応**: `itaru/marp` のデザインシステムを継承
- 🔄 **WebSocketでリアルタイム更新**: スライドが即座に反映

## アーキテクチャ

```
マイク入力
   ↓
Groq Whisper (STT)
   ↓
Groq LLM (スライドJSON生成)
   ↓
fal.ai FLUX.2 (画像生成)
   ↓
Marp Markdown生成
   ↓
HTMLレンダリング
   ↓
ブラウザでライブプレビュー
```

## セットアップ

### 1. リポジトリクローン

```bash
cd /Users/itarutomy/Documents/GitHub/itarutomy/realtime-slides
```

### 2. APIキー取得

- **Groq**: https://console.groq.com
- **fal.ai**: https://fal.ai

### 3. 環境変数設定

```bash
cp .env.example .env
# .env にAPIキーを入力
```

### 4. 依存関係インストール

```bash
# Node.js
npm install

# Python
pip install -e .
# または uv
uv pip install -e .
```

### 5. テンプレートの確認

`marp-templates/` はシンボリックリンクで親プロジェクトを参照しています：

```bash
ls -la marp-templates/
# templates -> .../marp/generator/templates
# theme -> .../marp/theme
```

## 使い方

### 1. APIサーバー起動

```bash
npm run dev
# → http://localhost:3000
```

### 2. スライド生成開始

```bash
# 連続モード（5秒ごとに録音・生成）
python src/main.py

# 1回だけ実行
python src/main.py --once

# 最大10回まで
python src/main.py --max 10
```

### 3. スライドプレビュー

```bash
# 別ターミナルで
npm run marp:serve
# → http://localhost:8080
```

または `output/slides.html` をブラウザで直接開く。

## APIエンドポイント

### REST API

| メソッド | エンドポイント | 説明 |
|----------|----------------|------|
| GET | `/health` | ヘルスチェック |
| GET | `/api/slides` | スライド一覧取得 |
| POST | `/api/slides` | スライド追加 |
| PUT | `/api/slides/:index` | スライド更新 |
| DELETE | `/api/slides/:index` | スライド削除 |
| PUT | `/api/slides` | 全スライド置換 |

### WebSocket

```javascript
const ws = new WebSocket("ws://localhost:3000");

// スライド追加
ws.send(JSON.stringify({
  type: "addSlide",
  slide: {
    type: "title-cover",
    data: { mainTitle: "テスト", subtitle: "サブタイトル" }
  }
}));
```

## プロジェクト構成

```
realtime-slides/
├── src/
│   ├── stt/              # 音声認識
│   │   └── groq_whisper.py
│   ├── llm/              # スライド生成
│   │   └── slide_generator.py
│   ├── image/            # 画像生成
│   │   └── flux_generator.py
│   ├── marp/             # Marpレンダリング
│   │   └── render.js
│   ├── api/              # APIサーバー
│   │   └── server.js
│   └── main.py           # メインエントリーポイント
├── marp-templates/       # テンプレート（シンボリックリンク）
│   ├── templates/        # → marp/generator/templates
│   └── theme/            # → marp/theme
├── config/               # 設定ファイル
├── output/               # 生成物（自動作成）
├── package.json
├── pyproject.toml
└── README.md
```

## 利用可能なスライドテンプレート

- `title-cover`: タイトルスライド
- `centered-image`: 画像中央配置
- `image-right-text-left`: 画像右・テキスト左
- `three-points`: 3ポイント紹介
- `single-case-detailed`: 詳細説明
- `four-quadrant-service-scope`: 4象限マトリクス

詳細は `marp-templates/templates/` を参照。

## 開発

```bash
# フォーマット
black src/
ruff check src/

# テスト
pytest tests/
```

## ライセンス

MIT

## 関連プロジェクト

- [itaru/marp](https://github.com/itaru/marp) - Marpスライドテンプレート集
