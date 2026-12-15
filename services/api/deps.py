"""Dependency container and FastAPI app state helpers."""

from dataclasses import dataclass

from services.api.embeddings.fake import FakeEmbeddingProvider
from services.api.embeddings.fastembed_provider import FastEmbedProvider
from services.api.embeddings.provider import EmbeddingProvider
from services.api.guardrails.classifier import TopicClassifier
from services.api.guardrails.router import GuardrailRouter
from services.api.llm.fake import FakeLLMProvider
from services.api.llm.openrouter import OpenRouterProvider
from services.api.llm.provider import LLMProvider
from services.api.ratelimit import RateLimiter
from services.api.retrieval.retriever import InMemoryRetriever, QdrantRetriever, Retriever
from services.api.sessions.memory_store import InMemorySessionStore
from services.api.sessions.store import SessionStore
from shared.clients.stt import HttpSttClient, SttClient
from shared.clients.tts import HttpTtsClient, TtsClient
from shared.settings import Settings


@dataclass
class AppContainer:
    settings: Settings
    embedder: EmbeddingProvider
    retriever: Retriever
    llm: LLMProvider
    sessions: SessionStore
    router: GuardrailRouter
    rate_limiter: RateLimiter
    stt_client: SttClient
    tts_client: TtsClient


def build_container(settings: Settings) -> AppContainer:
    """Wire production or replay/test adapters based on settings."""
    if settings.app_env == "test" or settings.llm_mode == "replay":
        embedder: EmbeddingProvider = FakeEmbeddingProvider(dim=settings.embed_dim)
        retriever: Retriever = InMemoryRetriever(embedder=embedder)
        llm: LLMProvider = FakeLLMProvider()
    else:
        embedder = FastEmbedProvider(model_name=settings.embed_model, dim=settings.embed_dim)
        retriever = QdrantRetriever(
            qdrant_url=settings.qdrant_url,
            collection_name=settings.qdrant_collection,
            embedder=embedder,
        )
        llm = (
            OpenRouterProvider(
                api_key=settings.openrouter_api_key,
                base_url=settings.openrouter_base_url,
                model=settings.llm_model,
                timeout_s=settings.llm_timeout_s,
                max_retries=settings.llm_max_retries,
            )
            if settings.openrouter_api_key
            else FakeLLMProvider()
        )

    sessions: SessionStore = InMemorySessionStore(
        ttl_seconds=settings.session_ttl_seconds,
        max_turns=settings.session_max_turns,
        token_budget=settings.session_token_budget,
    )
    classifier = TopicClassifier(
        embedder=embedder,
        out_of_scope_threshold=settings.topic_gate_threshold,
    )
    router = GuardrailRouter(
        classifier=classifier,
        retriever=retriever,
        llm=llm,
        sessions=sessions,
        top_k=settings.retrieval_top_k,
        score_threshold=settings.retrieval_score_threshold,
    )
    return AppContainer(
        settings=settings,
        embedder=embedder,
        retriever=retriever,
        llm=llm,
        sessions=sessions,
        router=router,
        rate_limiter=RateLimiter(limit_per_min=settings.rate_limit_per_min),
        stt_client=HttpSttClient(settings.stt_url, settings.internal_api_key),
        tts_client=HttpTtsClient(settings.tts_url, settings.internal_api_key),
    )
