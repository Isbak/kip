from typing import Any

import structlog

from kip.resolution.base import MatchResult

logger = structlog.get_logger(__name__)


class FuzzyResolver:
    """
    Fuzzy string-match entity resolution using rapidfuzz.

    Requires kip[fuzzy]: pip install kip[fuzzy]
    Matches on a single text field; returns best match above threshold.
    """

    def __init__(self, match_field: str, threshold: float = 0.85) -> None:
        try:
            import rapidfuzz  # noqa: F401
        except ImportError as e:
            raise ImportError(
                "FuzzyResolver requires kip[fuzzy]. Install with: pip install kip[fuzzy]"
            ) from e
        self._match_field = match_field
        self._threshold = threshold
        self._registry: dict[str, str] = {}  # canonical_value → entity_id

    async def resolve(self, fields: dict[str, Any]) -> MatchResult | None:
        from rapidfuzz import process

        value = fields.get(self._match_field)
        if value is None:
            return None
        query = str(value)
        if not self._registry:
            return None
        candidates = list(self._registry.keys())
        result = process.extractOne(query, candidates, score_cutoff=self._threshold * 100)
        if result is None:
            return None
        best_match, score, _ = result
        return MatchResult(
            entity_id=self._registry[best_match],
            score=score / 100.0,
            strategy="fuzzy",
            matched_on={self._match_field: best_match},
        )

    async def register(self, entity_id: str, fields: dict[str, Any]) -> None:
        value = fields.get(self._match_field)
        if value is None:
            raise ValueError(f"Cannot register entity: missing field '{self._match_field}'")
        self._registry[str(value)] = entity_id
