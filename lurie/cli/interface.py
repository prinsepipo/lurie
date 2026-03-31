import asyncio
import os

from lurie.agent.agent import agent
from lurie.agent.tools import AgentDeps
from lurie.embeddings.chroma import ChromaVectorStore
from lurie.embeddings.ollama_embedder import OllamaEmbedder
from lurie.ingestion.jikan_client import JikanClient
from lurie.observability import setup_tracing
from lurie.retrieval.retriever import Retriever


def run_cli() -> None:
    """Start the Lurie anime assistant REPL. Type /quit to exit."""
    if os.getenv("LURIE_DEBUG"):
        setup_tracing()

    store = ChromaVectorStore()
    embedder = OllamaEmbedder()
    retriever = Retriever(store=store, embedder=embedder)
    jikan = JikanClient()
    deps = AgentDeps(retriever=retriever, jikan=jikan)

    history = []

    print("Lurie — Anime AI Assistant")
    print("Type /quit to exit.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            return

        if not user_input:
            continue
        if user_input.lower() == "/quit":
            print("Goodbye!")
            return

        try:
            result = asyncio.run(
                agent.run(user_input, deps=deps, message_history=history)
            )
            history = result.all_messages()
            print(f"\nLurie: {result.output}\n")
        except Exception as exc:
            print(f"\nError: {exc}\n")
