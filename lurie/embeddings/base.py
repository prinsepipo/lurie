from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class SearchResult:
    id: str
    document: str
    metadata: dict
    distance: float


class VectorStore(ABC):
    """Abstract base class for vector stores. Swap implementations by subclassing."""

    @abstractmethod
    def add(
        self, id: str, document: str, embedding: list[float], metadata: dict
    ) -> None:
        """Add or update a document with its embedding (upsert by id)."""
        ...

    @abstractmethod
    def search(self, embedding: list[float], n_results: int = 5) -> list[SearchResult]:
        """Return the n_results most similar documents."""
        ...

    @abstractmethod
    def delete(self, id: str) -> None:
        """Remove a document by ID."""
        ...
