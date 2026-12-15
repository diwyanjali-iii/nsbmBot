"""Shared pytest fixtures for unit, contract, integration, and eval tests."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from services.api.deps import AppContainer, build_container
from services.api.main import create_app
from services.api.retrieval.retriever import InMemoryRetriever, RetrievedChunk
from services.ingest.chunker import chunk_document
from services.ingest.loader import load_corpus
from shared.schemas import SttResponse
from shared.settings import Settings

ROOT_DIR = Path(__file__).resolve().parents[1]


class FakeSttClient:
    def __init__(self, transcript: str = "What are the BSc Software Engineering modules?", fail: bool = False) -> None:
        self.transcript = transcript
        self.fail = fail

    async def transcribe(self, audio_bytes: bytes, filename: str = "audio.wav", language: str | None = "en") -> SttResponse:
        if self.fail:
            raise ConnectionError("STT service down")
        return SttResponse(transcript=self.transcript, confidence=0.96, language=language or "en", duration_s=1.2)


class FakeTtsClient:
    def __init__(self, fail: bool = False) -> None:
        self.fail = fail

    async def synthesize(self, text: str, voice: str | None = None) -> bytes:
        if self.fail:
            raise ConnectionError("TTS service down")
        return b"RIFF\x24\x00\x00\x00WAVEfmt "


@pytest.fixture
def test_settings() -> Settings:
    return Settings(
        app_env="test",
        llm_mode="replay",
        retrieval_score_threshold=0.1,
        rate_limit_per_min=100,
    )


@pytest.fixture
def seeded_container(test_settings: Settings) -> AppContainer:
    container = build_container(test_settings)
    docs = load_corpus(ROOT_DIR / "corpus" / "manifest.yaml", ROOT_DIR / "corpus" / "docs")
    chunks: list[RetrievedChunk] = []
    for doc in docs:
        for c in chunk_document(doc):
            chunks.append(
                RetrievedChunk(
                    doc_id=c.doc_id,
                    chunk_id=c.chunk_id,
                    title=c.title,
                    text=c.text,
                    score=1.0,
                    source_url=c.source_url,
                )
            )
    assert isinstance(container.retriever, InMemoryRetriever)
    container.retriever.add_chunks(chunks)
    container.stt_client = FakeSttClient()
    container.tts_client = FakeTtsClient()
    return container


@pytest.fixture
def client(test_settings: Settings, seeded_container: AppContainer) -> TestClient:
    app = create_app(settings=test_settings, container=seeded_container)
    return TestClient(app)
