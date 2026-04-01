import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from lurie.agent.agent import agent

STATIC_DIR = Path(__file__).parent / "static"

app = FastAPI(title="Lurie")

_deps = None
_sessions: dict[str, dict] = {}
_active_session_id: str | None = None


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


def _new_session() -> str:
    sid = str(uuid.uuid4())
    _sessions[sid] = {
        "id": sid,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "first_message": None,
        "pydantic_history": [],
        "display_messages": [],
    }
    return sid


class ChatRequest(BaseModel):
    message: str


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/chat")
async def chat(req: ChatRequest) -> dict:
    global _active_session_id
    if _active_session_id is None or _active_session_id not in _sessions:
        _active_session_id = _new_session()
    session = _sessions[_active_session_id]
    try:
        result = await agent.run(
            req.message, deps=_deps, message_history=session["pydantic_history"]
        )
        if session["first_message"] is None:
            session["first_message"] = req.message
        session["display_messages"].append({"role": "user", "text": req.message})
        session["display_messages"].append({"role": "lurie", "text": result.output})
        session["pydantic_history"] = result.all_messages()
        return {"response": result.output, "session_id": _active_session_id}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/chat/reset")
def reset() -> dict:
    global _active_session_id
    _active_session_id = _new_session()
    return {"ok": True}


@app.get("/sessions")
def get_sessions() -> list[dict]:
    # ISO 8601 UTC strings sort lexicographically == chronologically
    return sorted(
        [
            {
                "id": s["id"],
                "created_at": s["created_at"],
                "first_message": s["first_message"],
            }
            for s in _sessions.values()
            if s["first_message"] is not None
        ],
        key=lambda s: s["created_at"],
        reverse=True,
    )


@app.post("/sessions")
def create_session() -> dict:
    global _active_session_id
    _active_session_id = _new_session()
    return {"id": _active_session_id}


@app.post("/sessions/{session_id}/activate")
def activate_session(session_id: str) -> dict:
    global _active_session_id
    if session_id not in _sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    _active_session_id = session_id
    return {"display_messages": _sessions[session_id]["display_messages"]}


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
