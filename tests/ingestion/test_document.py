from lurie.ingestion.document import render_anime_document

FULL_ANIME = {
    "mal_id": 20,
    "title": "Naruto",
    "titles": [
        {"type": "Default", "title": "Naruto"},
        {"type": "English", "title": "Naruto"},
    ],
    "url": "https://myanimelist.net/anime/20/Naruto",
    "type": "TV",
    "synopsis": "A young ninja seeks recognition.",
    "background": "Adaptation of the manga.",
    "season": "fall",
    "year": 2002,
    "episodes": 220,
    "source": "Manga",
    "genres": [{"mal_id": 1, "type": "anime", "name": "Action", "url": "..."}],
    "status": "Finished Airing",
    "aired": {"string": "Oct 3, 2002 to Feb 8, 2007"},
    "duration": "23 min per ep",
    "broadcast": {"string": "Thursdays at 19:30"},
    "rating": "PG-13",
    "score": 7.98,
    "scored_by": 1500000,
    "rank": 750,
    "producers": [{"name": "TV Tokyo"}],
    "studios": [{"name": "Pierrot"}],
}


def test_render_includes_title():
    doc = render_anime_document(FULL_ANIME)
    assert "Naruto" in doc


def test_render_includes_mal_id():
    doc = render_anime_document(FULL_ANIME)
    assert "20" in doc


def test_render_includes_genres():
    doc = render_anime_document(FULL_ANIME)
    assert "Action" in doc


def test_render_includes_synopsis():
    doc = render_anime_document(FULL_ANIME)
    assert "A young ninja" in doc


def test_render_includes_studio():
    doc = render_anime_document(FULL_ANIME)
    assert "Pierrot" in doc


def test_render_handles_missing_optional_fields():
    minimal = {"mal_id": 1, "title": "Test Anime"}
    doc = render_anime_document(minimal)
    assert "Test Anime" in doc
    assert "1" in doc


def test_render_joins_multiple_genres():
    anime = {**FULL_ANIME, "genres": [{"name": "Action"}, {"name": "Adventure"}]}
    doc = render_anime_document(anime)
    assert "Action" in doc
    assert "Adventure" in doc


def test_render_handles_none_nested_fields():
    anime = {
        "mal_id": 5,
        "title": "Test",
        "aired": None,
        "broadcast": None,
        "genres": None,
    }
    doc = render_anime_document(anime)
    assert "Test" in doc  # Should not raise
