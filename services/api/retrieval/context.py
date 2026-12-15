"""Context assembly for grounded LLM generation."""

from services.api.retrieval.retriever import RetrievedChunk


def assemble_context(chunks: list[RetrievedChunk], max_chars: int = 4500) -> str:
    """Format retrieved chunks with [doc_id] headers for citation."""
    parts: list[str] = []
    total = 0
    for chunk in chunks:
        block = f"[{chunk.doc_id}] {chunk.title}\n{chunk.text.strip()}"
        if total + len(block) > max_chars and parts:
            break
        parts.append(block)
        total += len(block)
    return "\n\n".join(parts)
