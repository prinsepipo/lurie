from unittest.mock import MagicMock

from lurie.embeddings.base import SearchResult
from lurie.retrieval.retriever import Retriever


def test_search_returns_top_k_results():
    mock_embedder = MagicMock()
    mock_embedder.embed.return_value = [0.1] * 768

    mock_result = SearchResult(id="1", document="Naruto doc", metadata={}, distance=0.1)
    mock_store = MagicMock()
    mock_store.search.return_value = [mock_result]

    retriever = Retriever(store=mock_store, embedder=mock_embedder, top_k=3)
    results = retriever.search("What is Naruto?")

    mock_embedder.embed.assert_called_once_with("What is Naruto?")
    mock_store.search.assert_called_once_with([0.1] * 768, n_results=3)
    assert len(results) == 1
    assert results[0].document == "Naruto doc"


def test_search_returns_empty_list_when_no_results():
    mock_embedder = MagicMock()
    mock_embedder.embed.return_value = [0.0] * 768
    mock_store = MagicMock()
    mock_store.search.return_value = []

    retriever = Retriever(store=mock_store, embedder=mock_embedder)
    results = retriever.search("unknown query")

    mock_embedder.embed.assert_called_once_with("unknown query")
    mock_store.search.assert_called_once_with([0.0] * 768, n_results=5)
    assert results == []


def test_default_top_k_is_five():
    mock_embedder = MagicMock()
    mock_embedder.embed.return_value = [0.1] * 768
    mock_store = MagicMock()
    mock_store.search.return_value = []

    retriever = Retriever(store=mock_store, embedder=mock_embedder)
    retriever.search("query")

    mock_store.search.assert_called_once_with([0.1] * 768, n_results=5)
