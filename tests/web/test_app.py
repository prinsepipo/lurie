from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient

import lurie.web.app as web_app
from lurie.web.app import app


@pytest.fixture(autouse=True)
def reset_state(monkeypatch):
    monkeypatch.setattr(web_app, "_deps", MagicMock())
    monkeypatch.setattr(web_app, "_sessions", {})
    monkeypatch.setattr(web_app, "_active_session_id", None)


@pytest.fixture
def client():
    return TestClient(app)


def test_index_returns_html(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]


def test_chat_auto_creates_session(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.output = "Naruto is a classic shonen anime."
    mock_result.all_messages.return_value = []
    monkeypatch.setattr("lurie.web.app.agent.run", AsyncMock(return_value=mock_result))

    client.post("/chat", json={"message": "Tell me about Naruto"})

    assert web_app._active_session_id is not None
    assert web_app._active_session_id in web_app._sessions


def test_chat_returns_response_and_session_id(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.output = "Naruto is a classic shonen anime."
    mock_result.all_messages.return_value = []
    monkeypatch.setattr("lurie.web.app.agent.run", AsyncMock(return_value=mock_result))

    resp = client.post("/chat", json={"message": "Tell me about Naruto"})

    assert resp.status_code == 200
    data = resp.json()
    assert data["response"] == "Naruto is a classic shonen anime."
    assert "session_id" in data
    assert data["session_id"] == web_app._active_session_id


def test_chat_stores_display_messages(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.output = "Some response"
    mock_result.all_messages.return_value = ["msg1"]
    monkeypatch.setattr("lurie.web.app.agent.run", AsyncMock(return_value=mock_result))

    client.post("/chat", json={"message": "Hello"})

    session = web_app._sessions[web_app._active_session_id]
    assert session["display_messages"] == [
        {"role": "user", "text": "Hello"},
        {"role": "lurie", "text": "Some response"},
    ]


def test_chat_sets_first_message(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.output = "Some response"
    mock_result.all_messages.return_value = []
    monkeypatch.setattr("lurie.web.app.agent.run", AsyncMock(return_value=mock_result))

    client.post("/chat", json={"message": "Hello"})

    session = web_app._sessions[web_app._active_session_id]
    assert session["first_message"] == "Hello"


def test_chat_preserves_first_message_on_subsequent_turns(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.output = "Response"
    mock_result.all_messages.return_value = []
    monkeypatch.setattr("lurie.web.app.agent.run", AsyncMock(return_value=mock_result))

    client.post("/chat", json={"message": "First"})
    client.post("/chat", json={"message": "Second"})

    session = web_app._sessions[web_app._active_session_id]
    assert session["first_message"] == "First"


def test_chat_passes_session_history_to_agent(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.output = "Response"
    mock_result.all_messages.return_value = ["prior_msg"]
    mock_run = AsyncMock(return_value=mock_result)
    monkeypatch.setattr("lurie.web.app.agent.run", mock_run)

    client.post("/chat", json={"message": "First"})
    client.post("/chat", json={"message": "Second"})

    assert mock_run.call_args_list[1].kwargs["message_history"] == ["prior_msg"]


def test_chat_error_returns_500(client, monkeypatch):
    monkeypatch.setattr(
        "lurie.web.app.agent.run",
        AsyncMock(side_effect=Exception("Model unavailable")),
    )

    resp = client.post("/chat", json={"message": "Hello"})

    assert resp.status_code == 500
    assert "Model unavailable" in resp.json()["detail"]


def test_get_sessions_empty(client):
    resp = client.get("/sessions")
    assert resp.status_code == 200
    assert resp.json() == []


def test_get_sessions_returns_summary(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.output = "Response"
    mock_result.all_messages.return_value = []
    monkeypatch.setattr("lurie.web.app.agent.run", AsyncMock(return_value=mock_result))

    client.post("/chat", json={"message": "Tell me about Naruto"})

    resp = client.get("/sessions")
    data = resp.json()
    assert len(data) == 1
    assert data[0]["first_message"] == "Tell me about Naruto"
    assert "id" in data[0]
    assert "created_at" in data[0]
    assert "pydantic_history" not in data[0]
    assert "display_messages" not in data[0]


def test_post_sessions_creates_and_activates(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.output = "Response"
    mock_result.all_messages.return_value = []
    monkeypatch.setattr("lurie.web.app.agent.run", AsyncMock(return_value=mock_result))

    client.post("/chat", json={"message": "Hello"})
    old_id = web_app._active_session_id

    resp = client.post("/sessions")
    assert resp.status_code == 200
    new_id = resp.json()["id"]
    assert new_id != old_id
    assert web_app._active_session_id == new_id
    assert new_id in web_app._sessions


def test_activate_session_switches_and_returns_messages(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.output = "Response"
    mock_result.all_messages.return_value = []
    monkeypatch.setattr("lurie.web.app.agent.run", AsyncMock(return_value=mock_result))

    client.post("/chat", json={"message": "Hello"})
    sid = web_app._active_session_id

    client.post("/sessions")  # create new active session

    resp = client.post(f"/sessions/{sid}/activate")
    assert resp.status_code == 200
    data = resp.json()
    assert data["display_messages"] == [
        {"role": "user", "text": "Hello"},
        {"role": "lurie", "text": "Response"},
    ]
    assert web_app._active_session_id == sid


def test_activate_unknown_session_returns_404(client):
    resp = client.post("/sessions/does-not-exist/activate")
    assert resp.status_code == 404


def test_chat_reset_creates_new_session(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.output = "Response"
    mock_result.all_messages.return_value = []
    monkeypatch.setattr("lurie.web.app.agent.run", AsyncMock(return_value=mock_result))

    client.post("/chat", json={"message": "Hello"})
    old_id = web_app._active_session_id

    resp = client.post("/chat/reset")
    assert resp.status_code == 200
    assert resp.json() == {"ok": True}
    assert web_app._active_session_id != old_id
    assert web_app._active_session_id in web_app._sessions


def test_get_sessions_sorted_newest_first(client, monkeypatch):
    mock_result = MagicMock()
    mock_result.output = "Response"
    mock_result.all_messages.return_value = []
    monkeypatch.setattr("lurie.web.app.agent.run", AsyncMock(return_value=mock_result))

    client.post("/chat", json={"message": "First session"})
    client.post("/sessions")  # create new active session
    client.post("/chat", json={"message": "Second session"})

    resp = client.get("/sessions")
    data = resp.json()
    assert len(data) == 2
    assert data[0]["first_message"] == "Second session"
    assert data[1]["first_message"] == "First session"
