import requests


class OllamaEmbedder:
    """Converts text to embedding vectors using a local Ollama model."""

    def __init__(
        self,
        model: str = "nomic-embed-text",
        base_url: str = "http://localhost:11434",
    ) -> None:
        self._model = model
        self._base_url = base_url.rstrip("/")

    def embed(self, text: str) -> list[float]:
        """Return an embedding vector for the given text."""
        response = requests.post(
            f"{self._base_url}/api/embeddings",
            json={"model": self._model, "prompt": text},
            timeout=60,
        )
        if response.status_code != 200:
            raise RuntimeError(
                f"Ollama embedding failed: {response.status_code} {response.text}"
            )
        return response.json()["embedding"]
