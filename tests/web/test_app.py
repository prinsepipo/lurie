from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi.testclient import TestClient

import lurie.web.app as web_app
from lurie.web.app import app


@pytest.fixture(autouse=True)
def reset_state(monkeypatch):
    monkeypatch.setattr(web_app, "_deps", MagicMock())
    monkeypatch.setattr(web_app, "_history", [])


@pytest.fixture
def client():
    return TestClient(app)


def test_index_returns_html(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]


def test_chat_returns_response(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.output = "Naruto is a classic shonen anime."
    mock_result.all_messages.return_value = []

    monkeypatch.setattr(
        "lurie.web.app.agent.run",
        AsyncMock(return_value=mock_result),
    )

    resp = client.post("/chat", json={"message": "Tell me about Naruto"})

    assert resp.status_code == 200
    assert resp.json() == {"response": "Naruto is a classic shonen anime."}


def test_chat_updates_history(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.output = "Some response"
    mock_result.all_messages.return_value = ["msg1", "msg2"]

    monkeypatch.setattr(
        "lurie.web.app.agent.run",
        AsyncMock(return_value=mock_result),
    )

    client.post("/chat", json={"message": "Hello"})

    assert web_app._history == ["msg1", "msg2"]


def test_chat_passes_history_to_agent(client, monkeypatch):
    monkeypatch.setattr(web_app, "_history", ["prior_msg"])

    mock_result = MagicMock()
    mock_result.output = "Response"
    mock_result.all_messages.return_value = ["prior_msg", "new_msg"]

    mock_run = AsyncMock(return_value=mock_result)
    monkeypatch.setattr("lurie.web.app.agent.run", mock_run)

    client.post("/chat", json={"message": "Hello"})

    _, kwargs = mock_run.call_args
    assert kwargs["message_history"] == ["prior_msg"]


def test_chat_error_returns_500(client, monkeypatch):
    monkeypatch.setattr(
        "lurie.web.app.agent.run",
        AsyncMock(side_effect=Exception("Model unavailable")),
    )

    resp = client.post("/chat", json={"message": "Hello"})

    assert resp.status_code == 500
    assert "Model unavailable" in resp.json()["detail"]


def test_chat_reset_clears_history(client, monkeypatch):
    monkeypatch.setattr(web_app, "_history", ["msg1", "msg2"])

    resp = client.post("/chat/reset")

    assert resp.status_code == 200
    assert resp.json() == {"ok": True}
    assert web_app._history == []
