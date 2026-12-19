"""Retriever protocol, QdrantRetriever, and InMemoryRetriever."""

import math
from dataclasses import dataclass
from typing import Any, Protocol

from qdrant_client import QdrantClient
from qdrant_client.http import models as qm

from services.api.embeddings.provider import EmbeddingProvider
from shared.schemas import Citation


@dataclass(frozen=True)
class RetrievedChunk:
    doc_id: str
    chunk_id: str
    title: str
    text: str
    score: float
    source_url: str | None = None

    def to_citation(self) -> Citation:
        return Citation(
            doc_id=self.doc_id,
            title=self.title,
            source_url=self.source_url,
            chunk_id=self.chunk_id,
        )


class Retriever(Protocol):
    async def retrieve(
        self,
        query: str,
        top_k: int = 6,
        score_threshold: float = 0.35,
    ) -> list[RetrievedChunk]: ...

    async def ping(self) -> bool: ...


class QdrantRetriever:
    """Qdrant vector retriever filtering strictly on is_current=True."""

    def __init__(
        self,
        qdrant_url: str,
        collection_name: str,
        embedder: EmbeddingProvider,
    ) -> None:
        # Docker / remote Qdrant:
        # self._client = QdrantClient(url=qdrant_url, timeout=5.0, check_compatibility=False)
        if qdrant_url.startswith(("http://", "https://")):
            self._client = QdrantClient(url=qdrant_url, timeout=5.0, check_compatibility=False)
        else:
            self._client = QdrantClient(path=qdrant_url)
        self._collection = collection_name
        self._embedder = embedder

    async def ping(self) -> bool:
        try:
            self._client.get_collections()
            return True
        except Exception:
            return False

    async def retrieve(
        self,
        query: str,
        top_k: int = 6,
        score_threshold: float = 0.35,
    ) -> list[RetrievedChunk]:
        vector = self._embedder.embed([query])[0]
        flt = qm.Filter(
            must=[
                qm.FieldCondition(
                    key="is_current",
                    match=qm.MatchValue(value=True),
                )
            ]
        )
        res = self._client.query_points(
            collection_name=self._collection,
            query=vector,
            query_filter=flt,
            limit=top_k,
            score_threshold=score_threshold,
            with_payload=True,
        )
        chunks: list[RetrievedChunk] = []
        for point in res.points:
            payload: dict[str, Any] = point.payload or {}
            chunks.append(
                RetrievedChunk(
                    doc_id=str(payload.get("doc_id", "")),
                    chunk_id=str(payload.get("chunk_id", point.id)),
                    title=str(payload.get("title", "")),
                    text=str(payload.get("text", "")),
                    score=float(point.score),
                    source_url=payload.get("source_url"),
                )
            )
        return chunks


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return dot / (na * nb)


class InMemoryRetriever:
    """In-memory retriever for unit/integration/eval tests."""

    def __init__(self, embedder: EmbeddingProvider, chunks: list[RetrievedChunk] | None = None) -> None:
        self._embedder = embedder
        self._items: list[tuple[RetrievedChunk, list[float]]] = []
        self.healthy = True
        if chunks:
            self.add_chunks(chunks)

    def add_chunks(self, chunks: list[RetrievedChunk]) -> None:
        vectors = self._embedder.embed([f"{c.title}\n{c.text}" for c in chunks])
        for chunk, vec in zip(chunks, vectors, strict=True):
            self._items.append((chunk, vec))

    async def ping(self) -> bool:
        return self.healthy

    async def retrieve(
        self,
        query: str,
        top_k: int = 6,
        score_threshold: float = 0.35,
    ) -> list[RetrievedChunk]:
        if not self.healthy:
            raise ConnectionError("Simulated Qdrant outage")
        if not self._items:
            return []
        q_vec = self._embedder.embed([query])[0]
        scored: list[RetrievedChunk] = []
        for chunk, vec in self._items:
            sim = _cosine(q_vec, vec)
            if sim >= score_threshold:
                scored.append(
                    RetrievedChunk(
                        doc_id=chunk.doc_id,
                        chunk_id=chunk.chunk_id,
                        title=chunk.title,
                        text=chunk.text,
                        score=sim,
                        source_url=chunk.source_url,
                    )
                )
        scored.sort(key=lambda c: c.score, reverse=True)
        return scored[:top_k]
