from unittest.mock import patch


def test_chat_endpoint_success(client):
    mock_result = {
        "reply": "Sannu! Yaya za mu taimake ka?",
        "english_translation": "Hello! How can we help you?",
    }
    with patch("routers.chat.llm_service.generate_reply", return_value=mock_result):
        response = client.post(
            "/api/chat",
            json={
                "message": "Ina bukatar taimako",
                "language": "ha",
                "conversation_history": [],
                "context": "general",
            },
        )
    assert response.status_code == 200
    data = response.json()
    assert data["reply"] == mock_result["reply"]
    assert data["language"] == "ha"
    assert data["english_translation"] == mock_result["english_translation"]


def test_chat_endpoint_invalid_language(client):
    response = client.post(
        "/api/chat",
        json={
            "message": "Hello",
            "language": "xx",
            "conversation_history": [],
        },
    )
    assert response.status_code == 422


def test_chat_endpoint_llm_error(client):
    with patch(
        "routers.chat.llm_service.generate_reply",
        side_effect=RuntimeError("No API key"),
    ):
        response = client.post(
            "/api/chat",
            json={
                "message": "Hello",
                "language": "en",
                "conversation_history": [],
            },
        )
    assert response.status_code == 503
