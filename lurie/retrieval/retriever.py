from lurie.embeddings.base import SearchResult, VectorStore
from lurie.embeddings.ollama_embedder import OllamaEmbedder


class Retriever:
    """Embeds a query and retrieves the most similar documents from the vector store."""

    def __init__(
        self,
        store: VectorStore,
        embedder: OllamaEmbedder,
        top_k: int = 5,
    ) -> None:
        self._store = store
        self._embedder = embedder
        self._top_k = top_k

    def search(self, query: str) -> list[SearchResult]:
        """Return the top-k most relevant documents for the query."""
        embedding = self._embedder.embed(query)
        return self._store.search(embedding, n_results=self._top_k)
