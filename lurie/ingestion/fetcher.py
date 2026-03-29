import logging

from lurie.ingestion.jikan_client import JikanClient

logger = logging.getLogger(__name__)

MAX_ANIME = 1000
PAGE_SIZE = 25


def fetch_top_anime(client: JikanClient) -> list[dict]:
    """Fetch the top 1000 anime from Jikan's /top/anime endpoint.

    Paginates until 1000 items are collected or no more pages exist.
    Failed pages are logged and skipped without aborting the run.
    """
    anime_list: list[dict] = []
    page = 1

    while len(anime_list) < MAX_ANIME:
        try:
            data = client.get("/top/anime", params={"page": page, "limit": PAGE_SIZE})
        except Exception as exc:
            logger.warning("Failed to fetch page %d: %s. Skipping.", page, exc)
            page += 1
            if page > MAX_ANIME // PAGE_SIZE + 5:
                break
            continue

        items = data.get("data", [])
        if not items:
            break

        anime_list.extend(items)
        logger.info(
            "Fetched page %d (%d/%d)", page, min(len(anime_list), MAX_ANIME), MAX_ANIME
        )

        if not data.get("pagination", {}).get("has_next_page", False):
            break

        page += 1

    return anime_list[:MAX_ANIME]
