"""STT Module Tests"""

import pytest
from src.stt.groq_whisper import GroqSTT


@pytest.mark.skipif(not os.getenv("GROQ_API_KEY"), reason="GROQ_API_KEY not set")
def test_stt_init():
    """STT初期化テスト"""
    stt = GroqSTT()
    assert stt.model == "whisper-large-v3-turbo"
    assert stt.sample_rate == 16000


@pytest.mark.skipif(not os.getenv("GROQ_API_KEY"), reason="GROQ_API_KEY not set")
def test_record_chunk():
    """録音テスト"""
    stt = GroqSTT()
    audio = stt.record_chunk(duration=1.0)
    assert audio is not None
    assert len(audio) > 0
