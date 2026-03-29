import chromadb
import pytest

from lurie.embeddings.chroma import ChromaVectorStore


@pytest.fixture
def store(tmp_path):
    client = chromadb.EphemeralClient()
    import uuid

    collection_name = f"test_anime_{uuid.uuid4().hex[:8]}"
    return ChromaVectorStore(collection_name=collection_name, _client=client)


def test_add_and_search_returns_result(store):
    embedding = [0.1] * 768
    store.add(
        id="1",
        document="Naruto is a ninja anime.",
        embedding=embedding,
        metadata={"title": "Naruto"},
    )

    results = store.search(embedding=[0.1] * 768, n_results=1)

    assert len(results) == 1
    assert results[0].id == "1"
    assert "Naruto" in results[0].document
    assert results[0].metadata["title"] == "Naruto"
    assert isinstance(results[0].distance, float)


def test_upsert_is_idempotent(store):
    embedding = [0.1] * 768
    store.add(id="1", document="Original", embedding=embedding, metadata={"title": "A"})
    store.add(id="1", document="Updated", embedding=embedding, metadata={"title": "A"})

    results = store.search(embedding=embedding, n_results=1)
    assert results[0].document == "Updated"


def test_delete_removes_document(store):
    embedding = [0.2] * 768
    store.add(id="99", document="To be deleted.", embedding=embedding, metadata={})
    store.delete(id="99")

    results = store.search(embedding=embedding, n_results=5)
    ids = [r.id for r in results]
    assert "99" not in ids


def test_search_returns_multiple_results(store):
    for i in range(5):
        store.add(
            id=str(i),
            document=f"Anime {i}",
            embedding=[float(i) * 0.1] * 768,
            metadata={"title": f"Anime {i}"},
        )

    results = store.search(embedding=[0.0] * 768, n_results=3)
    assert len(results) == 3


def test_search_on_empty_collection_returns_empty_list(store):
    results = store.search(embedding=[0.1] * 768, n_results=5)
    assert results == []


def test_empty_metadata_not_visible_in_results(store):
    embedding = [0.3] * 768
    store.add(id="42", document="Test doc", embedding=embedding, metadata={})
    results = store.search(embedding=embedding, n_results=1)
    assert results[0].metadata == {}
