import time
from unittest.mock import MagicMock, patch

import pytest

from lurie.ingestion.jikan_client import JikanClient, RateLimiter


class TestRateLimiter:
    def test_allows_requests_within_limit(self):
        limiter = RateLimiter(per_second=3, per_minute=60)
        # Should not raise or sleep for the first 3 calls
        with patch("lurie.ingestion.jikan_client.time.sleep") as mock_sleep:
            for _ in range(3):
                limiter.acquire()
            mock_sleep.assert_not_called()

    def test_sleeps_when_per_second_exceeded(self):
        limiter = RateLimiter(per_second=3, per_minute=60)
        # Fill the per-second window
        now = time.time()
        for _ in range(3):
            limiter._second_window.append(now)
            limiter._minute_window.append(now)

        call_count = [0]

        def side_effect_sleep(duration):
            call_count[0] += 1
            if call_count[0] == 1:
                # After first sleep, advance time past the window expiry
                limiter._second_window.clear()

        with patch(
            "lurie.ingestion.jikan_client.time.sleep", side_effect=side_effect_sleep
        ) as mock_sleep:
            limiter.acquire()
            mock_sleep.assert_called_once()
            assert mock_sleep.call_args[0][0] > 0

    def test_sleeps_when_per_minute_exceeded(self):
        limiter = RateLimiter(per_second=3, per_minute=3)
        now = time.time()
        for _ in range(3):
            limiter._second_window.append(now - 2)  # expired for per-second
            limiter._minute_window.append(now)  # still active for per-minute

        call_count = [0]

        def side_effect_sleep(duration):
            call_count[0] += 1
            if call_count[0] == 1:
                # After first sleep, advance time past the window expiry
                limiter._minute_window.clear()

        with patch(
            "lurie.ingestion.jikan_client.time.sleep", side_effect=side_effect_sleep
        ) as mock_sleep:
            limiter.acquire()
            mock_sleep.assert_called_once()
            assert mock_sleep.call_args[0][0] > 0

    def test_rate_limiter_is_thread_safe(self):
        import threading

        limiter = RateLimiter(per_second=10, per_minute=60)
        errors = []

        def worker():
            try:
                limiter.acquire()
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=worker) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=5)

        assert not errors, f"Errors in threads: {errors}"
        assert not any(
            t.is_alive() for t in threads
        ), "Some threads are still running (possible deadlock)"


class TestJikanClient:
    def test_successful_get(self):
        client = JikanClient()
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"data": []}
        mock_response.raise_for_status.return_value = None

        with patch.object(client._session, "get", return_value=mock_response):
            result = client.get("/top/anime")

        assert result == {"data": []}

    def test_retries_on_429_then_succeeds(self):
        client = JikanClient()
        fail = MagicMock(status_code=429)
        ok = MagicMock(status_code=200, json=MagicMock(return_value={"data": "ok"}))
        ok.raise_for_status.return_value = None

        with (
            patch.object(client._session, "get", side_effect=[fail, fail, ok]),
            patch("lurie.ingestion.jikan_client.time.sleep"),
            patch.object(client._limiter, "acquire"),
        ):
            result = client.get("/anime/1")

        assert result == {"data": "ok"}

    def test_raises_after_max_retries(self):
        client = JikanClient()
        fail = MagicMock(status_code=429)

        with (
            patch.object(client._session, "get", return_value=fail),
            patch("lurie.ingestion.jikan_client.time.sleep"),
            patch.object(client._limiter, "acquire"),
        ):
            with pytest.raises(RuntimeError, match="Failed after"):
                client.get("/anime/1")

    def test_get_passes_params(self):
        client = JikanClient()
        mock_response = MagicMock(status_code=200, json=MagicMock(return_value={}))
        mock_response.raise_for_status.return_value = None

        with (
            patch.object(
                client._session, "get", return_value=mock_response
            ) as mock_get,
            patch.object(client._limiter, "acquire"),
        ):
            client.get("/top/anime", params={"page": 2, "limit": 25})

        mock_get.assert_called_once_with(
            "https://api.jikan.moe/v4/top/anime",
            params={"page": 2, "limit": 25},
            timeout=30,
        )
