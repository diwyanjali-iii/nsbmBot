"""Deterministic document chunker."""

import hashlib
from dataclasses import dataclass

from services.ingest.loader import CorpusDocument


@dataclass(frozen=True)
class DocumentChunk:
    point_id: str
    doc_id: str
    chunk_id: str
    chunk_index: int
    title: str
    category: str
    faculty: str
    source_url: str | None
    approved_by: str
    approved_on: str
    version: int
    effective_from: str
    is_current: bool
    text: str


def deterministic_chunk_id(doc_id: str, version: int, chunk_index: int) -> str:
    """Deterministic SHA-1 hex ID = sha1(doc_id + version + chunk_index)."""
    raw = f"{doc_id}:{version}:{chunk_index}".encode()
    return hashlib.sha1(raw).hexdigest()


def deterministic_uuid_from_sha1(hex_digest: str) -> str:
    """Format first 32 hex chars of SHA-1 as UUID for Qdrant point ID."""
    h = hex_digest[:32]
    return f"{h[0:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:32]}"


def chunk_document(
    doc: CorpusDocument,
    max_chars: int = 800,
    overlap_chars: int = 120,
) -> list[DocumentChunk]:
    """Split a CorpusDocument into deterministic overlapping chunks."""
    paragraphs = [p.strip() for p in doc.text.split("\n\n") if p.strip()]
    raw_chunks: list[str] = []
    current = ""

    for para in paragraphs:
        if len(current) + len(para) + 2 <= max_chars:
            current = f"{current}\n\n{para}".strip()
        else:
            if current:
                raw_chunks.append(current)
            if len(para) <= max_chars:
                tail = current[-overlap_chars:] if (current and overlap_chars > 0) else ""
                current = f"{tail}\n{para}".strip() if tail else para
            else:
                # Hard-split oversized paragraph
                step = max(1, max_chars - overlap_chars)
                for start in range(0, len(para), step):
                    raw_chunks.append(para[start : start + max_chars])
                current = ""

    if current:
        raw_chunks.append(current)

    if not raw_chunks:
        raw_chunks = [doc.title]

    chunks: list[DocumentChunk] = []
    for idx, text in enumerate(raw_chunks):
        cid = deterministic_chunk_id(doc.doc_id, doc.version, idx)
        chunks.append(
            DocumentChunk(
                point_id=deterministic_uuid_from_sha1(cid),
                doc_id=doc.doc_id,
                chunk_id=cid,
                chunk_index=idx,
                title=doc.title,
                category=doc.category,
                faculty=doc.faculty,
                source_url=doc.source_url,
                approved_by=doc.approved_by,
                approved_on=doc.approved_on,
                version=doc.version,
                effective_from=doc.effective_from,
                is_current=True,
                text=text,
            )
        )
    return chunks
