"""
Groq Whisper STT Module
音声チャンクをリアルタイムでテキスト化
"""

import os
import numpy as np
import sounddevice as sd
from groq import Groq
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class GroqSTT:
    """Groq Whisperを使用した音声認識クラス"""

    def __init__(self, model: str = "whisper-large-v3-turbo"):
        self.client = Groq(api_key=os.getenv("GROQ_API_KEY"))
        self.model = model
        self.sample_rate = 16000
        self.channels = 1

    def record_chunk(self, duration: float = 5.0) -> bytes:
        """
        指定した秒数だけ音声録音

        Args:
            duration: 録音時間（秒）

        Returns:
            録音データ（bytes）
        """
        frames = int(duration * self.sample_rate)
        recording = sd.rec(
            frames,
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype='int16'
        )
        sd.wait()
        return recording.tobytes()

    def transcribe(self, audio_data: bytes, language: str = "ja") -> Optional[str]:
        """
        音声データをテキスト化

        Args:
            audio_data: 録音データ（bytes）
            language: 言語コード（ja, en等）

        Returns:
            認識されたテキスト
        """
        try:
            import tempfile
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
                f.write(audio_data)
                f.flush()

                with open(f.name, "rb") as audio_file:
                    transcription = self.client.audio.transcriptions.create(
                        file=audio_file,
                        model=self.model,
                        language=language,
                        response_format="text"
                    )
                return transcription
        except Exception as e:
            print(f"STT Error: {e}")
            return None

    def transcribe_with_vad(self, duration: float = 5.0, silence_threshold: float = 0.01) -> Optional[str]:
        """
        VAD（Voice Activity Detection）付き録音・転写

        Args:
            duration: 最大録音時間（秒）
            silence_threshold: 無音判定閾値

        Returns:
            認識されたテキスト
        """
        frames = int(duration * self.sample_rate)
        recording = sd.rec(
            frames,
            samplerate=self.sample_rate,
            channels=self.channels,
            dtype='int16'
        )
        sd.wait()

        # 無音検出（簡易版）
        audio_array = np.frombuffer(recording, dtype=np.int16)
        if np.max(np.abs(audio_array)) < silence_threshold * 32768:
            return None  # 無音と判定

        return self.transcribe(recording.tobytes())


# CLIテスト用
if __name__ == "__main__":
    import time

    stt = GroqSTT()
    print("🎤 録音開始（5秒間）...")
    audio = stt.record_chunk(duration=5.0)
    print("📝 認識中...")
    text = stt.transcribe(audio)
    print(f"✅ 認識結果: {text}")
