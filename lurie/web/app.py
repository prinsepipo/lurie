from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from lurie.agent.agent import agent

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="Lurie")

_deps = None
_history: list = []


def init_deps() -> None:
    """Initialize agent dependencies. Call once before starting the server."""
    global _deps
    from lurie.agent.tools import AgentDeps
    from lurie.embeddings.chroma import ChromaVectorStore
    from lurie.embeddings.ollama_embedder import OllamaEmbedder
    from lurie.ingestion.jikan_client import JikanClient
    from lurie.retrieval.retriever import Retriever

    store = ChromaVectorStore()
    embedder = OllamaEmbedder()
    retriever = Retriever(store=store, embedder=embedder)
    jikan = JikanClient()
    _deps = AgentDeps(retriever=retriever, jikan=jikan)


class ChatRequest(BaseModel):
    message: str


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/chat")
async def chat(req: ChatRequest) -> dict:
    global _history
    try:
        result = await agent.run(req.message, deps=_deps, message_history=_history)
        _history = result.all_messages()
        return {"response": result.output}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/chat/reset")
def reset() -> dict:
    global _history
    _history = []
    return {"ok": True}


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
