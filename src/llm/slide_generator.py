"""
LLM Slide Generator Module
発言テキストからスライドJSONを生成
"""

import os
import json
from groq import Groq
from typing import Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()


class SlideGenerator:
    """LLMを使用してスライドJSONを生成するクラス"""

    def __init__(self, model: str = "llama-3.3-70b-versatile"):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model = model
        self.system_prompt = self._build_system_prompt()

    def _build_system_prompt(self) -> str:
        return """あなたはプレゼンテーションスライドを生成するAIアシスタントです。

ユーザーの発言から、最適なスライド構成をJSON形式で出力してください。

出力JSONの形式:
```json
{
  "type": "テンプレート名（例: centered-image, image-right-text-left, three-points, title-only等）",
  "data": {
    "title": "スライドタイトル",
    "content": "メインコンテンツ",
    "bullets": ["ポイント1", "ポイント2", "ポイント3"],
    "image_prompt": "FLUX.2で生成する画像の詳細なプロンプト（英語）"
  }
}
```

使用可能なテンプレートタイプ:
- title-cover: タイトルスライド
- centered-image: 画像中央配置
- image-right-text-left: 画像右・テキスト左
- three-points: 3ポイント紹介
- single-case-detailed: 詳細説明
- four-quadrant-service-scope: 4象限マトリクス

画像プロンプトはFLUX.2向けに最適化し、詳細かつ具体的に記述してください。"""

    def generate_slide(self, transcript: str, context: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        発言テキストからスライドJSONを生成

        Args:
            transcript: 発言テキスト
            context: 前後の文脈（オプション）

        Returns:
            スライドJSONデータ
        """
        try:
            messages = [
                {"role": "system", "content": self.system_prompt}
            ]

            if context:
                messages.append({
                    "role": "user",
                    "content": f"文脈: {context}\n\n今回の発言: {transcript}"
                })
            else:
                messages.append({
                    "role": "user",
                    "content": transcript
                })

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.7,
                max_tokens=2000
            )

            result = json.loads(response.choices[0].message.content)
            return result

        except Exception as e:
            print(f"LLM Error: {e}")
            return None

    def refine_slide(self, slide_data: Dict[str, Any], feedback: str) -> Optional[Dict[str, Any]]:
        """
        既存のスライドをフィードバックに基づいて修正

        Args:
            slide_data: 現在のスライドデータ
            feedback: フィードバック

        Returns:
            修正されたスライドデータ
        """
        try:
            messages = [
                {"role": "system", "content": self.system_prompt},
                {
                    "role": "user",
                    "content": f"""現在のスライド: {json.dumps(slide_data, ensure_ascii=False)}

フィードバック: {feedback}

このフィードバックに基づいてスライドを改善してください。JSON形式で出力してください。"""
                }
            ]

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                response_format={"type": "json_object"},
                temperature=0.5,
                max_tokens=2000
            )

            result = json.loads(response.choices[0].message.content)
            return result

        except Exception as e:
            print(f"Refine Error: {e}")
            return None


# CLIテスト用
if __name__ == "__main__":
    generator = SlideGenerator()
    test_transcript = """
    今日はAI活用による業務効率化についてお話しします。
    特に、GroqとFLUX.2を使ったリアルタイムスライド生成ツールを紹介します。
    これにより、プレゼンテーション準備時間を90%削減できます。
    """

    print("📝 スライド生成中...")
    slide = generator.generate_slide(test_transcript)
    print(f"✅ 生成結果:\n{json.dumps(slide, ensure_ascii=False, indent=2)}")
