"""LLMProvider protocol and result types."""

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


@dataclass(frozen=True)
class LLMResult:
    content: str
    usage: dict[str, int] = field(default_factory=dict)


class LLMProvider(Protocol):
    async def generate(self, system_prompt: str, messages: list[ChatMessage]) -> LLMResult: ...
