from unittest.mock import MagicMock, call

import pytest

from lurie.ingestion.fetcher import fetch_top_anime


def _page_response(has_next: bool = True, count: int = 25) -> dict:
    return {
        "data": [{"mal_id": i, "title": f"Anime {i}"} for i in range(count)],
        "pagination": {"has_next_page": has_next},
    }


def test_fetches_multiple_pages():
    client = MagicMock()
    client.get.side_effect = [
        _page_response(),
        _page_response(has_next=False, count=10),
    ]

    result = fetch_top_anime(client)

    assert len(result) == 35
    assert client.get.call_count == 2


def test_stops_at_1000_items():
    client = MagicMock()
    # Return 25 items per page, always has_next_page
    client.get.return_value = _page_response()

    result = fetch_top_anime(client)

    assert len(result) == 1000
    assert client.get.call_count == 40  # 1000 / 25 pages


def test_skips_failed_page_and_continues():
    client = MagicMock()
    client.get.side_effect = [
        _page_response(),
        Exception("Network error"),
        _page_response(has_next=False, count=10),
    ]

    result = fetch_top_anime(client)

    assert len(result) == 35  # 25 from page 1 + 10 from page 3
    assert client.get.call_count == 3


def test_returns_empty_list_when_no_data():
    client = MagicMock()
    client.get.return_value = {"data": [], "pagination": {"has_next_page": False}}

    result = fetch_top_anime(client)

    assert result == []


def test_breaks_after_too_many_consecutive_failures():
    client = MagicMock()
    # Always raise an exception
    client.get.side_effect = Exception("Permanent failure")

    result = fetch_top_anime(client)

    # Should terminate without raising and return empty list
    assert result == []
    # Should have stopped after MAX_ANIME // PAGE_SIZE + 5 = 45 attempts
    assert client.get.call_count <= 46
