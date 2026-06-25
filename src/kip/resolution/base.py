from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable


@dataclass(frozen=True)
class MatchResult:
    """Result of an entity resolution attempt."""

    entity_id: str
    score: float
    strategy: str
    matched_on: dict[str, Any]


@runtime_checkable
class AbstractResolver(Protocol):
    """
    Resolves a set of fields to a canonical entity ID.

    Returns None if no match found — callers should then mint a new entity ID.
    """

    async def resolve(self, fields: dict[str, Any]) -> MatchResult | None: ...

    async def register(self, entity_id: str, fields: dict[str, Any]) -> None: ...
