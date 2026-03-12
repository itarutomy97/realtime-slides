"""
Real-time Slides Main Entry Point
音声録音 → STT → LLM → 画像生成 → スライド更新 のパイプライン
"""

import os
import asyncio
import time
import json
import websockets
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

from src.stt.groq_whisper import GroqSTT
from src.llm.slide_generator import SlideGenerator
from src.image.flux_generator import FLUXGenerator

load_dotenv()

# WebSocketサーバーURL
WS_SERVER = os.getenv("WS_SERVER", "ws://localhost:3000")


class RealtimeSlidesPipeline:
    """リアルタイムスライド生成パイプライン"""

    def __init__(self, enable_images: bool = True):
        self.stt = GroqSTT()
        self.llm = SlideGenerator()
        self.image_gen = FLUXGenerator()
        self.enable_images = enable_images and self.image_gen.enabled
        self.ws: Optional[websockets.WebSocketClientProtocol] = None
        self.context = []
        self.is_running = False

        if enable_images and not self.image_gen.enabled:
            print("⚠️  画像生成は無効です（FAL_API_KEY未設定）")

    async def connect_websocket(self):
        """WebSocketサーバーに接続"""
        try:
            self.ws = await websockets.connect(WS_SERVER)
            print(f"✅ WebSocket接続成功: {WS_SERVER}")
        except Exception as e:
            print(f"❌ WebSocket接続失敗: {e}")
            self.ws = None

    async def send_slide_update(self, slide_data: dict):
        """スライド更新をWebSocketで送信"""
        if self.ws:
            try:
                await self.ws.send(json.dumps({
                    "type": "addSlide",
                    "slide": slide_data
                }))
                print("📤 スライド更新を送信")
            except Exception as e:
                print(f"❌ 送信エラー: {e}")

    def process_speech(self, audio_data: bytes) -> Optional[dict]:
        """
        音声データを処理してスライドを生成

        Args:
            audio_data: 録音データ

        Returns:
            スライドJSONデータ
        """
        # STT
        print("🎤 音声認識中...")
        text = self.stt.transcribe(audio_data)

        if not text or len(text.strip()) < 10:
            print("⏭️ 有効な発言が検出されませんでした")
            return None

        print(f"📝 認識結果: {text}")

        # LLMでスライド生成
        print("🧠 スライド生成中...")
        context_str = " | ".join(self.context[-3:]) if self.context else None
        slide_data = self.llm.generate_slide(text, context=context_str)

        if not slide_data:
            print("❌ スライド生成に失敗")
            return None

        # 文脈を更新
        self.context.append(text)
        if len(self.context) > 5:
            self.context.pop(0)

        # 画像生成（オプション）
        if self.enable_images and "image_prompt" in slide_data.get("data", {}):
            print("🎨 画像生成中...")
            image_prompt = slide_data["data"]["image_prompt"]
            image_url = self.image_gen.generate_from_slide_data(image_prompt)

            if image_url:
                slide_data["data"]["image_url"] = image_url
                print(f"✅ 画像生成完了")
            else:
                print("⚠️ 画像生成スキップ（プレースホルダー使用）")

        return slide_data

    async def run_once(self, duration: float = 5.0):
        """
        1回の録音→処理サイクルを実行

        Args:
            duration: 録音時間（秒）
        """
        # 録音
        print(f"\n🎙️ 録音開始（{duration}秒）...")
        audio_data = self.stt.record_chunk(duration=duration)
        print("✅ 録音完了")

        # 処理
        slide_data = self.process_speech(audio_data)

        if slide_data:
            print("📊 スライドデータ生成完了")
            print(json.dumps(slide_data, ensure_ascii=False, indent=2))

            # WebSocketで送信
            await self.send_slide_update(slide_data)
        else:
            print("⏭️ スキップ")

    async def run_continuous(self, duration: float = 5.0, max_iterations: int = 0):
        """
        連続実行モード

        Args:
            duration: 1回の録音時間
            max_iterations: 最大反復回数（0で無限）
        """
        self.is_running = True
        iteration = 0

        print("🚀 連続モード開始（Ctrl+Cで停止）")

        try:
            await self.connect_websocket()

            while self.is_running:
                if max_iterations > 0 and iteration >= max_iterations:
                    print(f"\n🏁 {max_iterations}回完了しました")
                    break

                await self.run_once(duration)
                iteration += 1

        except KeyboardInterrupt:
            print("\n⏹️ 停止しました")
        finally:
            self.is_running = False
            if self.ws:
                await self.ws.close()


def main():
    """メイン関数"""
    import argparse

    parser = argparse.ArgumentParser(description="Real-time Slides Generator")
    parser.add_argument("--duration", type=float, default=5.0, help="Recording duration per cycle (seconds)")
    parser.add_argument("--max", type=int, default=0, help="Max iterations (0 for infinite)")
    parser.add_argument("--once", action="store_true", help="Run once and exit")
    parser.add_argument("--no-images", action="store_true", help="Disable image generation")
    args = parser.parse_args()

    enable_images = not args.no_images
    pipeline = RealtimeSlidesPipeline(enable_images=enable_images)

    if args.once:
        # 単発実行
        asyncio.run(pipeline.connect_websocket())
        audio = pipeline.stt.record_chunk(duration=args.duration)
        slide = pipeline.process_speech(audio)
        if slide:
            asyncio.run(pipeline.send_slide_update(slide))
    else:
        # 連続実行
        asyncio.run(pipeline.run_continuous(duration=args.duration, max_iterations=args.max))


if __name__ == "__main__":
    main()
