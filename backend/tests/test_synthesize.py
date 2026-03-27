from unittest.mock import patch


def test_synthesize_endpoint_success(client):
    fake_audio = b"\xff\xfb\x90\x00" * 100  # fake MP3 bytes

    with patch("routers.synthesize.tts_service.synthesize", return_value=fake_audio):
        response = client.post(
            "/api/synthesize",
            json={"text": "Sannu da zuwa", "language": "ha"},
        )

    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/mpeg"
    assert len(response.content) > 0


def test_synthesize_endpoint_invalid_language(client):
    response = client.post(
        "/api/synthesize",
        json={"text": "Hello", "language": "xx"},
    )
    assert response.status_code == 422


def test_synthesize_endpoint_tts_error(client):
    with patch(
        "routers.synthesize.tts_service.synthesize",
        side_effect=RuntimeError("TTS unavailable"),
    ):
        response = client.post(
            "/api/synthesize",
            json={"text": "Hello", "language": "en"},
        )
    assert response.status_code == 503
