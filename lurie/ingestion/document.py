from pathlib import Path

from jinja2 import Environment, FileSystemLoader, Template

_TEMPLATES_DIR = Path(__file__).parent.parent.parent / "docs" / "templates"
_env = Environment(loader=FileSystemLoader(str(_TEMPLATES_DIR)), autoescape=False)
_template: Template = _env.get_template("anime.md")


def render_anime_document(anime: dict) -> str:
    """Render an anime dict from the Jikan API into a Markdown document."""
    genres = ", ".join(
        g.get("name", "") for g in (anime.get("genres") or []) if g.get("name")
    )
    producers = ", ".join(
        p.get("name", "") for p in (anime.get("producers") or []) if p.get("name")
    )
    studios = ", ".join(
        s.get("name", "") for s in (anime.get("studios") or []) if s.get("name")
    )
    titles = ", ".join(
        t.get("title", "") for t in (anime.get("titles") or []) if t.get("title")
    )
    aired = (anime.get("aired") or {}).get("string", "")
    broadcast = (anime.get("broadcast") or {}).get("string", "")

    return _template.render(
        main_title=anime.get("title", ""),
        mal_id=anime.get("mal_id", ""),
        titles=titles,
        url=anime.get("url", ""),
        type=anime.get("type", ""),
        synopsis=anime.get("synopsis", ""),
        background=anime.get("background", ""),
        season=anime.get("season", ""),
        year=anime.get("year", ""),
        episodes=anime.get("episodes", ""),
        source=anime.get("source", ""),
        genres=genres,
        status=anime.get("status", ""),
        aired=aired,
        duration=anime.get("duration", ""),
        broadcast=broadcast,
        rating=anime.get("rating", ""),
        score=anime.get("score", ""),
        scored_by=anime.get("scored_by", ""),
        rank=anime.get("rank", ""),
        producers=producers,
        studios=studios,
    )
