import chromadb

from lurie.embeddings.base import SearchResult, VectorStore


class ChromaVectorStore(VectorStore):
    """ChromaDB implementation of VectorStore. Swap by subclassing VectorStore."""

    def __init__(
        self,
        path: str = "./chroma_db",
        collection_name: str = "anime",
        _client: chromadb.ClientAPI | None = None,
    ) -> None:
        self._client = _client or chromadb.PersistentClient(path=path)
        self._collection = self._client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )

    def add(
        self, id: str, document: str, embedding: list[float], metadata: dict
    ) -> None:
        # ChromaDB requires non-empty metadata dicts; use a default if empty
        safe_metadata = metadata if metadata else {"_empty": True}
        self._collection.upsert(
            ids=[id],
            documents=[document],
            embeddings=[embedding],
            metadatas=[safe_metadata],
        )

    def search(self, embedding: list[float], n_results: int = 5) -> list[SearchResult]:
        if n_results < 1:
            return []
        try:
            results = self._collection.query(
                query_embeddings=[embedding],
                n_results=n_results,
                include=["documents", "metadatas", "distances"],
            )
        except Exception:
            return []
        return [
            SearchResult(
                id=results["ids"][0][i],
                document=results["documents"][0][i],
                metadata={
                    k: v for k, v in results["metadatas"][0][i].items() if k != "_empty"
                },
                distance=results["distances"][0][i],
            )
            for i in range(len(results["ids"][0]))
        ]

    def delete(self, id: str) -> None:
        self._collection.delete(ids=[id])
