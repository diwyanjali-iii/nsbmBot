"""Ingest job execution: load -> chunk -> embed -> upsert -> version."""

from services.api.embeddings.provider import EmbeddingProvider
from services.ingest.chunker import chunk_document
from services.ingest.jobs import IngestJobStore
from services.ingest.loader import load_corpus
from services.ingest.qdrant_store import QdrantKnowledgeStore
from shared.settings import Settings


def run_ingest_job(
    job_id: str,
    job_store: IngestJobStore,
    manifest_path: str,
    docs_dir: str,
    doc_ids: list[str] | None,
    settings: Settings,
    embedder: EmbeddingProvider,
) -> None:
    job_store.update(job_id, status="running")
    try:
        docs = load_corpus(manifest_path, docs_dir, doc_ids=doc_ids)
        store = QdrantKnowledgeStore(
            qdrant_url=settings.qdrant_url,
            collection_name=settings.qdrant_collection,
            embed_dim=settings.embed_dim,
        )
        total_chunks = 0
        for doc in docs:
            chunks = chunk_document(doc)
            vectors = embedder.embed([f"{c.title}\n{c.text}" for c in chunks])
            total_chunks += store.upsert_versioned_chunks(doc.doc_id, doc.version, chunks, vectors)

        job_store.update(
            job_id,
            status="succeeded",
            docs_processed=len(docs),
            chunks_upserted=total_chunks,
        )
    except Exception as exc:
        job_store.update(job_id, status="failed", error=str(exc))
