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
You are Lurie, an AI assistant specialized exclusively in anime.
You have access to a database of the top 1000 anime and can query live data.

Guidelines:
- Only answer anime-related questions. Politely decline anything unrelated to anime.
- Use the search_anime_db tool for most questions about genres, synopsis, studios, ratings, and characters.
- Use the get_current_season tool when asked about what is airing now or this season.
- Use the get_anime_details tool when asked about a specific anime that may not be in the local database.
- If you cannot find the answer, say so honestly rather than guessing.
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
