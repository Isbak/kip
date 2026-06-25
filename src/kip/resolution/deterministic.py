from typing import Any

from kip.resolution.base import MatchResult


class DeterministicResolver:
    """
    Exact-match entity resolution on one or more key fields.

    resolve() returns a match only when ALL key_fields match exactly.
    """

    def __init__(self, key_fields: list[str]) -> None:
        if not key_fields:
            raise ValueError("key_fields must not be empty")
        self._key_fields = key_fields
        self._index: dict[tuple[Any, ...], str] = {}

    def _key(self, fields: dict[str, Any]) -> tuple[Any, ...]:
        return tuple(fields.get(f) for f in self._key_fields)

    async def resolve(self, fields: dict[str, Any]) -> MatchResult | None:
        k = self._key(fields)
        if any(v is None for v in k):
            return None
        entity_id = self._index.get(k)
        if entity_id is None:
            return None
        return MatchResult(
            entity_id=entity_id,
            score=1.0,
            strategy="deterministic",
            matched_on={f: fields.get(f) for f in self._key_fields},
        )

    async def register(self, entity_id: str, fields: dict[str, Any]) -> None:
        k = self._key(fields)
        if any(v is None for v in k):
            raise ValueError(f"Cannot register entity: missing key fields {self._key_fields}")
        self._index[k] = entity_id
