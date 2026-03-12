"""
FLUX.2 Image Generator Module
fal.ai FLUX.2を使用して画像を生成
"""

import os
import asyncio
from typing import Optional
from dotenv import load_dotenv

try:
    from fal_client import AsyncClient
except ImportError:
    AsyncClient = None

load_dotenv()


class FLUXGenerator:
    """FLUX.2を使用した画像生成クラス"""

    # プレースホルダー画像パターン
    PLACEHOLDER_SVG = """data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='800' height='600'%3E%3Crect fill='%23f3f4f6' width='800' height='600'/%3E%3Ctext x='50%25' y='50%25' dominant-baseline='middle' text-anchor='middle' font-family='sans-serif' font-size='24' fill='%236b7280'%3E{prompt}%3C/text%3E%3C/svg%3E"""

    def __init__(self, model: str = "fal-ai/flux-schnell"):
        if AsyncClient is None:
            raise ImportError("fal-client not installed. Run: pip install fal-client")

        self.client = None  # Lazy initialization
        self.model = model
        self.api_key = os.getenv("FAL_API_KEY")
        self.enabled = bool(self.api_key)  # APIキーがある場合のみ有効

    async def _get_client(self):
        if self.client is None:
            self.client = AsyncClient(key=self.api_key)
        return self.client

    def generate(self, prompt: str) -> Optional[str]:
        """
        画像を生成してURLを返す

        Args:
            prompt: 生成プロンプト（英語推奨）

        Returns:
            画像URL
        """
        return asyncio.run(self.generate_async(prompt))

    async def generate_async(self, prompt: str) -> Optional[str]:
        """
        画像を非同期で生成

        Args:
            prompt: 生成プロンプト

        Returns:
            画像URL、またはプレースホルダー
        """
        # APIキーがない場合はプレースホルダーを返す
        if not self.enabled:
            print("⚠️  FAL_API_KEY not set, using placeholder")
            return self._placeholder(prompt)

        try:
            client = await self._get_client()
            result = await client.run(
                self.model,
                arguments={
                    "prompt": prompt,
                    "num_inference_steps": 4,
                    "num_images": 1,
                    "enable_safety_checker": True
                }
            )

            if result and "images" in result and len(result["images"]) > 0:
                return result["images"][0]["url"]
            return self._placeholder(prompt)

        except Exception as e:
            print(f"⚠️  FLUX Error: {e}, using placeholder")
            return self._placeholder(prompt)

    def generate_from_slide_data(self, image_prompt: str) -> Optional[str]:
        """
        スライドデータから画像生成用プロンプトを加工して生成

        Args:
            image_prompt: 画像プロンプト

        Returns:
            画像URL、またはプレースホルダー
        """
        # APIキーがない場合は即座にプレースホルダーを返す
        if not self.enabled:
            return self._placeholder(image_prompt)

        # FLUX.2最適化：プロンプトの前処理
        optimized_prompt = self._optimize_prompt(image_prompt)
        return self.generate(optimized_prompt)

    def _placeholder(self, prompt: str) -> str:
        """
        プレースホルダー画像を生成

        Args:
            prompt: 元のプロンプト

        Returns:
            プレースホルダーSVGデータURI
        """
        # プロンプトを短くして表示
        short_prompt = (prompt[:30] + "...") if len(prompt) > 30 else prompt
        encoded = short_prompt.replace("'", "\\'")
        return self.PLACEHOLDER_SVG.format(prompt=encoded)

    def _optimize_prompt(self, prompt: str) -> str:
        """
        FLUX.2向けにプロンプトを最適化

        Args:
            prompt: 元のプロンプト

        Returns:
            最適化されたプロンプト
        """
        # 品質向上の接尾辞
        quality_suffixes = [
            "professional presentation slide",
            "high quality",
            "clean design",
            "modern aesthetic"
        ]

        # プロンプトが短すぎる場合は補完
        if len(prompt) < 50:
            prompt = f"A professional presentation illustration of {prompt}"

        # クオリティ接尾辞を追加
        return f"{prompt}, {', '.join(quality_suffixes)}"


# CLIテスト用
if __name__ == "__main__":
    import time

    generator = FLUXGenerator()
    test_prompt = "AI robot collaborating with humans in a modern office, natural lighting, minimal design"

    print("🎨 画像生成中...")
    start = time.time()
    url = generator.generate(test_prompt)
    elapsed = time.time() - start

    if url:
        print(f"✅ 生成完了 ({elapsed:.1f}秒)")
        print(f"🔗 URL: {url}")
    else:
        print("❌ 生成失敗")
