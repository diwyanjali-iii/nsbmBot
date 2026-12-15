"""Manifest and markdown corpus loader."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class CorpusDocument:
    doc_id: str
    title: str
    category: str
    faculty: str
    source_url: str | None
    approved_by: str
    approved_on: str
    effective_from: str
    version: int
    language: str
    tags: list[str]
    text: str


def load_corpus(
    manifest_path: str | Path,
    docs_dir: str | Path,
    doc_ids: list[str] | None = None,
) -> list[CorpusDocument]:
    """Load approved documents from manifest.yaml and docs_dir."""
    manifest_file = Path(manifest_path)
    docs_root = Path(docs_dir)
    entries: list[dict[str, Any]] = yaml.safe_load(manifest_file.read_text(encoding="utf-8")) or []

    docs: list[CorpusDocument] = []
    for entry in entries:
        doc_id = str(entry["doc_id"])
        if doc_ids is not None and doc_id not in doc_ids:
            continue
        rel_file = entry.get("file") or f"{doc_id}.md"
        md_path = docs_root / rel_file
        text = md_path.read_text(encoding="utf-8").strip()
        docs.append(
            CorpusDocument(
                doc_id=doc_id,
                title=str(entry["title"]),
                category=str(entry["category"]),
                faculty=str(entry.get("faculty", "computing")),
                source_url=entry.get("source_url"),
                approved_by=str(entry["approved_by"]),
                approved_on=str(entry["approved_on"]),
                effective_from=str(entry["effective_from"]),
                version=int(entry["version"]),
                language=str(entry.get("language", "en")),
                tags=[str(t) for t in entry.get("tags", [])],
                text=text,
            )
        )
    return docs
