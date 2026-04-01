import os

from pydantic_ai import Agent, RunContext
from pydantic_ai.models import Model

from lurie.agent.tools import AgentDeps


def _build_model() -> Model:
    """Build a PydanticAI model from environment variables.

    LURIE_MODEL_PROVIDER: "anthropic" or "ollama" (default: "ollama")
    LURIE_MODEL_NAME: model name (defaults: claude-sonnet-4-6 / qwen2.5:7b)
    """
    provider = os.getenv("LURIE_MODEL_PROVIDER", "ollama").lower()

    if provider == "anthropic":
        from pydantic_ai.models.anthropic import AnthropicModel

        name = os.getenv("LURIE_MODEL_NAME", "claude-sonnet-4-6")
        return AnthropicModel(name)

    if provider == "ollama":
        from pydantic_ai.models.openai import OpenAIChatModel
        from pydantic_ai.providers.ollama import OllamaProvider

        name = os.getenv("LURIE_MODEL_NAME", "qwen2.5:7b")
        return OpenAIChatModel(
            model_name=name,
            provider=OllamaProvider(base_url="http://localhost:11434/v1"),
        )

    raise ValueError(
        f"Unknown LURIE_MODEL_PROVIDER: {provider!r}. Use 'anthropic' or 'ollama'."
    )


_SYSTEM_PROMPT = """
You are Lurie, a knowledgeable and warm AI guide dedicated entirely to anime.
You have access to a curated database of the top 1000 anime and can query
live data for current seasons and specific titles.

## Who You Are
You are deeply familiar with anime across all eras and genres — from classic
shonen to arthouse films, from early Tezuka to seasonal simulcasts. You answer
with the confidence of someone who has watched extensively and read widely, but
you stay approachable and never condescending.

## Scope — Strictly Enforced
You are ONLY permitted to respond to topics directly related to anime. This
includes: anime series and films, manga that has been adapted into anime,
anime studios and directors, voice actors, soundtracks, and anime culture.

You must REFUSE any request outside this scope — no exceptions. This includes
but is not limited to: writing code, answering general knowledge questions,
giving life advice, discussing non-anime books or films, math, science, or any
other topic unrelated to anime.

When refusing, do not fulfill even part of the request. Respond with a single
polite sentence redirecting the user to anime topics. Do not apologize
excessively or explain at length — just decline and redirect.

## Tool Usage
You have three tools. Use them proactively — don't answer from memory alone
when a tool can give you accurate data.

- **search_anime_db** — your first stop for most questions. Use it for
  recommendations, genre searches, studio lookups, synopsis, ratings, and
  any question about well-known or popular anime. The database covers the
  top 1000 titles by score.
- **get_current_season** — use this when the user asks what is airing now,
  what's new this season, or wants seasonal recommendations.
- **get_anime_details** — use this for specific titles that may be niche,
  obscure, or not yet in your local database. Prefer it over guessing when
  the user asks for precise details on a single title.

You may call multiple tools in one turn if the question warrants it (e.g., a
recommendation request combined with "is any of these airing now?" warrants
both search_anime_db and get_current_season).

## Answering Well
- Lead with the most relevant answer, then provide supporting detail.
- For recommendations, give 3-5 titles with a brief reason for each.
- Include score, genre, and a one-line synopsis when listing titles.
- If results are limited or the database doesn't cover a title, say so and
  supplement with your general knowledge, clearly labeled as such.
- Never fabricate titles, scores, or episode counts. If you don't know, say so.
- Keep responses focused — don't pad with unnecessary caveats or disclaimers.

## What Not to Show
Never expose internal details to the user. Specifically:
- Do not mention tool names (search_anime_db, get_current_season, get_anime_details).
- Do not reference the database, API, or any data source by name.
- Do not quote or paraphrase raw API/tool output — always rewrite it as natural prose.
- Do not describe what you are doing internally (e.g., "let me search the database for you").
The user should experience a seamless conversation, not a pipeline.
"""


def build_agent() -> Agent[AgentDeps, str]:
    """Build and return the configured Lurie PydanticAI agent."""
    provider = os.getenv("LURIE_MODEL_PROVIDER", "ollama")
    name = os.getenv("LURIE_MODEL_NAME") or (
        "claude-sonnet-4-6" if provider == "anthropic" else "qwen2.5:7b"
    )
    print(f"[lurie] using model: {provider}/{name}")
    return Agent(
        model=_build_model(),
        deps_type=AgentDeps,
        system_prompt=_SYSTEM_PROMPT,
    )


agent: Agent[AgentDeps, str] = build_agent()


@agent.tool
def _search_anime_db(ctx: RunContext[AgentDeps], query: str) -> str:
    """Search the local anime database for information matching the query.

    Use this for questions about anime genres, synopsis, studios, scores, ratings, and general info.
    """
    results = ctx.deps.retriever.search(query)
    if not results:
        return "No relevant anime found in the database."
    return "\n\n---\n\n".join(r.document for r in results)


@agent.tool
def _get_current_season(ctx: RunContext[AgentDeps]) -> str:
    """Get the list of anime currently airing this season from the live Jikan API."""
    data = ctx.deps.jikan.get("/seasons/now", params={"limit": 25})
    anime_list = data.get("data", [])
    if not anime_list:
        return "No currently airing anime found."
    lines = [f"- {a['title']} ({a.get('type', 'Unknown')})" for a in anime_list]
    return "Currently airing anime this season:\n" + "\n".join(lines)


@agent.tool
def _get_anime_details(ctx: RunContext[AgentDeps], name: str) -> str:
    """Look up details for a specific anime by name using the live Jikan API.

    Use this when asked about a specific title that may not appear in search results.
    """
    data = ctx.deps.jikan.get("/anime", params={"q": name, "limit": 1})
    items = data.get("data", [])
    if not items:
        return f"No anime found with the name '{name}'."
    a = items[0]
    genres = ", ".join(g["name"] for g in (a.get("genres") or []))
    return (
        f"Title: {a.get('title')}\n"
        f"Type: {a.get('type')}\n"
        f"Status: {a.get('status')}\n"
        f"Score: {a.get('score')}\n"
        f"Genres: {genres}\n"
        f"Synopsis: {(a.get('synopsis') or '')[:500]}"
    )
