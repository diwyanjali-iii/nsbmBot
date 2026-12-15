"""Unit tests for corpus loader and deterministic chunker."""

from pathlib import Path

import pytest

from services.ingest.chunker import chunk_document, deterministic_chunk_id
from services.ingest.loader import load_corpus

ROOT_DIR = Path(__file__).resolve().parents[2]


@pytest.mark.unit
def test_load_corpus_and_deterministic_chunks() -> None:
    docs = load_corpus(ROOT_DIR / "corpus" / "manifest.yaml", ROOT_DIR / "corpus" / "docs")
    assert len(docs) >= 5

    doc = docs[0]
    c1 = chunk_document(doc)
    c2 = chunk_document(doc)
    assert len(c1) >= 1
    assert [c.chunk_id for c in c1] == [c.chunk_id for c in c2]
    assert c1[0].chunk_id == deterministic_chunk_id(doc.doc_id, doc.version, 0)
