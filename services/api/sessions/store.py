"""SessionStore protocol and turn model."""

from dataclasses import dataclass
from typing import Literal, Protocol


@dataclass(frozen=True)
class Turn:
    role: Literal["user", "assistant"]
    content: str


class SessionStore(Protocol):
    def get(self, session_id: str) -> list[Turn]: ...
    def append(self, session_id: str, turn: Turn) -> None: ...
    def clear(self, session_id: str) -> None: ...
