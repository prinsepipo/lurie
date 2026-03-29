import logging

from lurie.embeddings.chroma import ChromaVectorStore
from lurie.embeddings.ollama_embedder import OllamaEmbedder
from lurie.ingestion.document import render_anime_document
from lurie.ingestion.fetcher import fetch_top_anime
from lurie.ingestion.jikan_client import JikanClient

logger = logging.getLogger(__name__)


def run_ingestion() -> None:
    """Fetch top 1000 anime from Jikan, embed them, and store in ChromaDB.

    Safe to re-run — documents are upserted by mal_id.
    Requires Ollama to be running with nomic-embed-text available.
    """
    client = JikanClient()
    embedder = OllamaEmbedder()
    store = ChromaVectorStore()

    print("Fetching top anime from Jikan API...")
    anime_list = fetch_top_anime(client)
    print(f"Fetched {len(anime_list)} anime. Embedding and storing...")

    for i, anime in enumerate(anime_list):
        mal_id = str(anime["mal_id"])
        try:
            document = render_anime_document(anime)
            embedding = embedder.embed(document)
            metadata = {
                "mal_id": mal_id,
                "title": anime.get("title") or "",
                "status": anime.get("status") or "",
                "season": anime.get("season") or "",
                "year": str(anime.get("year") or ""),
                "genres": ", ".join(g["name"] for g in (anime.get("genres") or [])),
            }
            store.add(
                id=mal_id, document=document, embedding=embedding, metadata=metadata
            )
        except Exception as exc:
            logger.warning(
                "Failed to process anime mal_id=%s: %s. Skipping.", mal_id, exc
            )
            continue
        if (i + 1) % 100 == 0:
            print(f"Stored {i + 1}/{len(anime_list)}")

    print(f"Ingestion complete. {len(anime_list)} anime stored.")


if __name__ == "__main__":
    run_ingestion()
