import base64
from io import BytesIO
from unittest.mock import patch

from pydub import AudioSegment


def _make_wav_bytes(duration_ms: int = 2000) -> bytes:
    """Generate a silent WAV file for testing."""
    segment = AudioSegment.silent(duration=duration_ms, frame_rate=16000)
    buf = BytesIO()
    segment.export(buf, format="wav")
    return buf.getvalue()


def test_voice_text_pipeline(client):
    mock_llm = {
        "reply": "Sannu! Yaya abin ya kasance?",
        "english_translation": "Hello! How are things?",
    }
    fake_audio = b"\xff\xfb\x90\x00" * 50

    with (
        patch("routers.voice.llm_service.generate_reply", return_value=mock_llm),
        patch("routers.voice.tts_service.synthesize", return_value=fake_audio),
    ):
        response = client.post(
            "/api/voice/text",
            json={
                "text": "Ina so in sani",
                "language": "ha",
                "conversation_history": [],
                "context": "general",
            },
        )

    assert response.status_code == 200
    data = response.json()
    assert data["transcript"] == "Ina so in sani"
    assert data["reply_text"] == mock_llm["reply"]
    assert data["detected_language"] == "ha"
    # Verify base64 audio is decodable
    decoded = base64.b64decode(data["reply_audio_base64"])
    assert len(decoded) > 0
    assert data["processing_time_ms"] >= 0
