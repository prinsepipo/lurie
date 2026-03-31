# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```sh
# Install dependencies
uv sync

# Run the CLI assistant
uv run python main.py

# Run ingestion (fetch top 1000 anime, embed, store in ChromaDB)
uv run python -m lurie.ingestion.run

# Run all tests
uv run pytest

# Run a single test file
uv run pytest tests/ingestion/test_jikan_client.py

# Format code (isort + black)
uv run bash ./scripts/format.sh
```

## Architecture

Lurie is a RAG-based anime AI assistant. Data flows through three stages:

**1. Ingestion** (`lurie/ingestion/`)
- `fetcher.py` — paginates through Jikan API `/top/anime` to collect up to 1000 entries
- `document.py` — renders raw anime JSON into a Markdown text document for embedding
- `jikan_client.py` — rate-limited HTTP client (3 req/s, 60 req/min) with retry logic for the Jikan API v4
- `run.py` — orchestrates fetch → embed → upsert pipeline; idempotent (upserts by `mal_id`)

**2. Embeddings + Vector Store** (`lurie/embeddings/`)
- `base.py` — `VectorStore` and `Embedder` abstract base classes; swap implementations by subclassing
- `ollama_embedder.py` — calls Ollama's `nomic-embed-text` model at `http://localhost:11434`
- `chroma.py` — `ChromaVectorStore` persists to `./chroma_db` using cosine similarity

**3. Agent + Retrieval** (`lurie/agent/`, `lurie/retrieval/`)
- `retriever.py` — embeds a query and calls `VectorStore.search()`
- `agent.py` — PydanticAI agent using Ollama (`qwen2.5:7b`) with three tools: `search_anime_db`, `get_current_season`, `get_anime_details`
- `tools.py` — `AgentDeps` dataclass wiring `Retriever` and `JikanClient` into the agent

**4. CLI** (`lurie/cli/interface.py`)
- Simple REPL that wires all components and calls `agent.run()` in a loop

## Runtime Requirements

Both Ollama models must be pulled before running:
- `nomic-embed-text` — used during ingestion and at query time for embeddings
- `qwen2.5:7b` — the LLM powering the agent (default)

The LLM provider can be switched via environment variables:
- `LURIE_MODEL_PROVIDER` — `"ollama"` (default) or `"anthropic"`
- `LURIE_MODEL_NAME` — overrides the default model for the selected provider
- `ANTHROPIC_API_KEY` — required when using the `anthropic` provider

Ingestion must be run at least once before the assistant can answer database queries.

## Version Control

**IMPORTANT**

Do not run `git add`, `git rm`, `git reset`, `git revert`, `git commit`, `git push` commands.
