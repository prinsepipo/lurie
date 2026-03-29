from dataclasses import dataclass

from lurie.ingestion.jikan_client import JikanClient
from lurie.retrieval.retriever import Retriever


@dataclass
class AgentDeps:
    """Dependencies injected into every agent tool via RunContext.deps."""

    retriever: Retriever
    jikan: JikanClient
