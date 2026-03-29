from unittest.mock import MagicMock

from lurie.agent.agent import _get_anime_details, _get_current_season, _search_anime_db
from lurie.agent.tools import AgentDeps
from lurie.embeddings.base import SearchResult


def _make_deps(retriever_results=None, jikan_data=None):
    mock_retriever = MagicMock()
    mock_retriever.search.return_value = retriever_results or []

    mock_jikan = MagicMock()
    mock_jikan.get.return_value = jikan_data or {"data": []}

    return AgentDeps(retriever=mock_retriever, jikan=mock_jikan)


def _make_ctx(deps):
    mock_ctx = MagicMock()
    mock_ctx.deps = deps
    return mock_ctx


def test_search_tool_returns_documents():
    results = [
        SearchResult(
            id="1", document="Naruto is a ninja anime.", metadata={}, distance=0.1
        ),
    ]
    ctx = _make_ctx(_make_deps(retriever_results=results))

    result = _search_anime_db(ctx, "ninja anime")
    assert "Naruto is a ninja anime." in result


def test_search_tool_returns_no_results_message():
    ctx = _make_ctx(_make_deps(retriever_results=[]))

    result = _search_anime_db(ctx, "obscure anime")
    assert "No relevant" in result


def test_search_tool_joins_multiple_results():
    results = [
        SearchResult(id="1", document="Doc A", metadata={}, distance=0.1),
        SearchResult(id="2", document="Doc B", metadata={}, distance=0.2),
    ]
    ctx = _make_ctx(_make_deps(retriever_results=results))

    result = _search_anime_db(ctx, "query")
    assert "Doc A" in result
    assert "Doc B" in result
    assert "---" in result  # documents are separated


def test_get_current_season_formats_list():
    jikan_data = {
        "data": [
            {"title": "Anime A", "type": "TV"},
            {"title": "Anime B", "type": "Movie"},
        ]
    }
    ctx = _make_ctx(_make_deps(jikan_data=jikan_data))

    result = _get_current_season(ctx)
    assert "Anime A" in result
    assert "Anime B" in result


def test_get_current_season_returns_message_when_empty():
    ctx = _make_ctx(_make_deps(jikan_data={"data": []}))

    result = _get_current_season(ctx)
    assert "No currently airing" in result


def test_get_anime_details_formats_response():
    jikan_data = {
        "data": [
            {
                "title": "Attack on Titan",
                "type": "TV",
                "status": "Finished Airing",
                "score": 9.0,
                "genres": [{"name": "Action"}, {"name": "Drama"}],
                "synopsis": "Giants threaten humanity.",
            }
        ]
    }
    ctx = _make_ctx(_make_deps(jikan_data=jikan_data))

    result = _get_anime_details(ctx, "Attack on Titan")
    assert "Attack on Titan" in result
    assert "Action" in result


def test_get_anime_details_not_found():
    ctx = _make_ctx(_make_deps(jikan_data={"data": []}))

    result = _get_anime_details(ctx, "Nonexistent Anime")
    assert "No anime found" in result


def test_agent_deps_has_retriever_and_jikan():
    deps = _make_deps()
    assert hasattr(deps, "retriever")
    assert hasattr(deps, "jikan")
