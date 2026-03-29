import threading
import time
from collections import deque

import requests

BASE_URL = "https://api.jikan.moe/v4"
MAX_RETRIES = 3


class RateLimiter:
    """Sliding window rate limiter enforcing per-second and per-minute limits."""

    def __init__(self, per_second: int = 3, per_minute: int = 60):
        self._per_second = per_second
        self._per_minute = per_minute
        self._second_window: deque[float] = deque()
        self._minute_window: deque[float] = deque()
        self._lock = threading.Lock()

    def acquire(self) -> None:
        """Block until a request slot is available."""
        while True:
            with self._lock:
                now = time.time()
                while self._second_window and now - self._second_window[0] >= 1.0:
                    self._second_window.popleft()
                while self._minute_window and now - self._minute_window[0] >= 60.0:
                    self._minute_window.popleft()

                if (
                    len(self._second_window) < self._per_second
                    and len(self._minute_window) < self._per_minute
                ):
                    self._second_window.append(now)
                    self._minute_window.append(now)
                    return

                wait = float("inf")
                if len(self._second_window) >= self._per_second:
                    wait = min(wait, 1.0 - (now - self._second_window[0]))
                if len(self._minute_window) >= self._per_minute:
                    wait = min(wait, 60.0 - (now - self._minute_window[0]))

            # Lock is released here — sleep without holding the lock
            if wait > 0:
                time.sleep(wait)
            # Loop back and re-acquire lock for next check


class JikanClient:
    """Rate-limited HTTP client for the Jikan API v4."""

    def __init__(self) -> None:
        self._session = requests.Session()
        self._limiter = RateLimiter(per_second=3, per_minute=60)

    def get(self, path: str, params: dict | None = None) -> dict:
        """Make a rate-limited GET request. Retries up to 3 times on 429."""
        url = f"{BASE_URL}{path}"
        for attempt in range(MAX_RETRIES):
            self._limiter.acquire()
            response = self._session.get(url, params=params, timeout=30)
            if response.status_code == 429:
                backoff = 2**attempt
                time.sleep(backoff)
                continue
            response.raise_for_status()
            return response.json()
        raise RuntimeError(f"Failed after {MAX_RETRIES} retries: GET {url}")
