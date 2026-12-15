"""Deterministic fake/replay LLM provider for offline TDD and CI."""

import re

from services.api.llm.provider import ChatMessage, LLMResult

_CHUNK_HEADER_RE = re.compile(r"\[(?P<doc_id>[^\]]+)\]\s*(?P<title>[^\n]+)\n(?P<body>.*?)(?=\n\[|\Z)", re.DOTALL)


class FakeLLMProvider:
    """Grounded deterministic LLM double that synthesizes answers from retrieved context."""

    def __init__(self, canned_reply: str | None = None, should_fail: bool = False) -> None:
        self._canned_reply = canned_reply
        self._should_fail = should_fail
        self.calls: list[tuple[str, list[ChatMessage]]] = []

    async def generate(self, system_prompt: str, messages: list[ChatMessage]) -> LLMResult:
        self.calls.append((system_prompt, messages))
        if self._should_fail:
            raise RuntimeError("Simulated LLM upstream failure")
        if self._canned_reply is not None:
            return LLMResult(
                content=self._canned_reply,
                usage={"prompt_tokens": 50, "completion_tokens": 25},
            )

        last_user = next((m.content for m in reversed(messages) if m.role == "user"), "")
        matches = list(_CHUNK_HEADER_RE.finditer(last_user))
        if not matches:
            return LLMResult(
                content=(
                    "Welcome to the NSBM Faculty of Computing! Please reach out to "
                    "computing@nsbm.ac.lk for more details."
                ),
                usage={"prompt_tokens": 40, "completion_tokens": 20},
            )

        snippets: list[str] = []
        for m in matches[:2]:
            doc_id = m.group("doc_id").strip()
            body = " ".join(m.group("body").strip().split())
            snippets.append(f"{body[:240]} [{doc_id}]")

        reply = "Here is what I found from the NSBM Faculty of Computing knowledge base: " + " ".join(snippets)
        return LLMResult(
            content=reply,
            usage={"prompt_tokens": 120, "completion_tokens": max(15, len(reply) // 4)},
        )
