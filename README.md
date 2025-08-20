# Lurie

## Overview

An AI assistant that provides information about anime/manga. Lurie is the name of the AI.


## System Architecture

We will be using RAG (Retrieval-Augmented Generation) technique to enable LLMs to retrieve and incorporate new information.
This allows LLMs to use domain-specific and/or updated information that is not available in the training data

* **Data Source**
    * **Jikan API**: This will be our main data source for our anime/manga database. We will save the data from the api and convert it to embeddings.
    * **Vector Database**: Database storage for the embeddings.
* **LLM**: (TBD)


## Requirements

### REQ01. Anime/Manga Documents
- [ ] Using Jikan API, we will request as much data as possible and save it into a text document (Markdown files or JSON).

### REQ02. Embedding and Vector Database
- [ ] Once we have the documents, we can then embed these and store it in a Vector database.

### REQ03. AI Assistant
- [ ] With the use of LLMs, it will process and analyze queries and retrieve relevant data from the database and generate valuable responses.

### REQ04. UI/UX
- [ ] End users will be able to interact with the AI assistant in a simple and clean interface providing smooth experience.


## Jikan API

Jikan (時間) is an unofficial & open-source API for the “most active online anime + manga community and database” — MyAnimeList.

[https://jikan.moe/](https://jikan.moe/)


## Usage

### Formatting

To maintain consistent formatting.

```sh
uv run bash ./scripts/format.sh
```
