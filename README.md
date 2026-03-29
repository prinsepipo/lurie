# Lurie

## Overview

An AI assistant that provides information about anime. Lurie is the name of the AI agent.


## System Architecture

Uses RAG (Retrieval-Augmented Generation) to ground LLM responses in an up-to-date anime database.

* **Data Source**
    * **Jikan API**: Primary data source — fetches the top 1000 anime and supports live queries for current season and specific titles.
    * **Vector Database**: ChromaDB with cosine similarity, persisted locally at `./chroma_db`.
* **Embeddings**:
    * **Ollama**: `nomic-embed-text` model running locally.
* **LLM**:
    * **Ollama** (default): `qwen2.5:7b` via PydanticAI with tool-calling support.
    * **Anthropic** (optional): any Claude model (e.g. `claude-sonnet-4-6`) via `ANTHROPIC_API_KEY`.


## Requirements

### REQ01. Anime Documents
- [x] Using Jikan API, we will request as much data as possible and save it into a text document (Markdown files or JSON).

### REQ02. Embedding and Vector Database
- [x] Once we have the documents, we can then embed these and store it in a Vector database.

### REQ03. AI Assistant
- [x] With the use of LLMs, it will process and analyze queries and retrieve relevant data from the database and generate valuable responses.

### REQ04. UI/UX
- [ ] End users will be able to interact with the AI assistant in a simple and clean interface providing smooth experience.


## Jikan API

Jikan (時間) is an unofficial & open-source API for the “most active online anime + manga community and database” — MyAnimeList.

[https://jikan.moe/](https://jikan.moe/)


## Usage

### Setup

Pull the required Ollama models before running:

```sh
ollama pull nomic-embed-text
ollama pull qwen2.5:7b
```

Install dependencies:

```sh
uv sync
```

### Ingestion

Fetch the top 1000 anime from Jikan, embed them, and store in ChromaDB. Run once before starting the assistant (safe to re-run — documents are upserted):

```sh
uv run python -m lurie.ingestion.run
```

### Running the Assistant

```sh
uv run python main.py
```

Type `/quit` to exit.

### Fixing a Corrupted Database

If ChromaDB becomes corrupted or you want to start fresh, delete the persisted database and re-run ingestion:

```sh
rm -rf ./chroma_db
uv run python -m lurie.ingestion.run
```

### Testing

Run all tests:

```sh
uv run pytest
```

Run a single test file:

```sh
uv run pytest tests/ingestion/test_jikan_client.py
```

### Formatting

To maintain consistent formatting:

```sh
uv run bash ./scripts/format.sh
```
