from unittest.mock import MagicMock, patch

import pytest

from lurie.embeddings.ollama_embedder import OllamaEmbedder


def test_embed_returns_list_of_floats():
    embedder = OllamaEmbedder()
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"embedding": [0.1, 0.2, 0.3]}

    with patch(
        "lurie.embeddings.ollama_embedder.requests.post", return_value=mock_response
    ):
        result = embedder.embed("Attack on Titan")

    assert isinstance(result, list)
    assert result == [0.1, 0.2, 0.3]


def test_embed_sends_correct_payload():
    embedder = OllamaEmbedder(
        model="nomic-embed-text", base_url="http://localhost:11434"
    )
    mock_response = MagicMock(
        status_code=200, json=MagicMock(return_value={"embedding": []})
    )

    with patch(
        "lurie.embeddings.ollama_embedder.requests.post", return_value=mock_response
    ) as mock_post:
        embedder.embed("some anime")

    mock_post.assert_called_once_with(
        "http://localhost:11434/api/embeddings",
        json={"model": "nomic-embed-text", "prompt": "some anime"},
        timeout=60,
    )


def test_embed_raises_on_non_200():
    embedder = OllamaEmbedder()
    mock_response = MagicMock(status_code=500, text="Internal Server Error")

    with patch(
        "lurie.embeddings.ollama_embedder.requests.post", return_value=mock_response
    ):
        with pytest.raises(RuntimeError, match="Ollama embedding failed"):
            embedder.embed("test")
