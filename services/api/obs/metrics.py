"""Prometheus metrics for the NSBM Bot API."""

from prometheus_client import Counter, Histogram

CHAT_REQUESTS = Counter(
    "nsbm_chat_requests_total",
    "Total chat requests",
    ["channel", "intent", "action"],
)
VOICE_REQUESTS = Counter(
    "nsbm_voice_requests_total",
    "Total voice query requests",
    ["status"],
)
GUARDRAIL_VIOLATIONS = Counter(
    "nsbm_guardrail_violations_total",
    "Total output guardrail replacements",
    ["reason"],
)
LLM_DEGRADED = Counter(
    "nsbm_llm_degraded_total",
    "Total degraded responses due to upstream failures",
    ["component"],
)
CHAT_LATENCY = Histogram(
    "nsbm_chat_latency_seconds",
    "Chat request latency in seconds",
)
