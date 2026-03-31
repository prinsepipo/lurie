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

### Observability (Phoenix UI)

Lurie has opt-in tracing via [Arize Phoenix](https://phoenix.arize.com/). When enabled, Phoenix starts a local UI that shows every agent run, tool call, and LLM request as a trace.

Enable it by setting `LURIE_DEBUG=1`:

```sh
LURIE_DEBUG=1 uv run python main.py
```

On startup you'll see:

```
[lurie] Phoenix UI: http://localhost:6006
```

> **Note:** If port 6006 is already in use, Phoenix picks another port automatically — check the printed URL.

#### Finding your traces

1. Open the URL printed at startup in a browser.
2. In the left sidebar, click **Projects**.
3. Click the **lurie** project — this is created automatically on first run.
4. Click **Traces** in the left sidebar. The list is empty until you send a message.
5. Go back to the CLI, type a question, and press Enter.
6. Return to the browser — a new row appears in the Traces list. Click it.

#### What you'll see in a trace

Each trace represents one message sent to the assistant. It contains a tree of spans:

```
agent (root span — full agent.run() duration)
├── tool: search_anime_db    ← inputs: query string; output: retrieved docs or "No relevant..."
├── tool: get_current_season ← output: list of airing titles
├── tool: get_anime_details  ← inputs: title; output: formatted details
└── LLM request              ← the prompt sent and raw response from the model
```

Not every span appears in every trace — only the tools the agent chose to call are shown. Click any span row to expand its attributes panel on the right, which shows the exact inputs and outputs.

Phoenix runs in-process for the duration of the session and stops when you exit the CLI.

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
