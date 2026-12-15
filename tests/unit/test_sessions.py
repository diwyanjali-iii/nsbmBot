"""Unit tests for InMemorySessionStore."""

import pytest

from services.api.sessions.memory_store import InMemorySessionStore
from services.api.sessions.store import Turn


@pytest.mark.unit
def test_session_store_bounds_turns_and_tokens() -> None:
    store = InMemorySessionStore(ttl_seconds=60, max_turns=4, token_budget=50)
    for i in range(6):
        store.append("s1", Turn(role="user", content=f"msg {i} " * 5))
    turns = store.get("s1")
    assert len(turns) <= 4
    assert turns[-1].content.startswith("msg 5")

    store.clear("s1")
    assert store.get("s1") == []
