from typing import Any, Protocol, runtime_checkable

from kip.domain.canonical import CanonicalRecord
from kip.extraction.base import ExtractionResult


@runtime_checkable
class AbstractMapper(Protocol):
    """Maps an ExtractionResult to a CanonicalRecord."""

    async def map(
        self,
        result: ExtractionResult,
        source_record_id: str,
        entity_id: str | None = None,
    ) -> CanonicalRecord: ...

    def describe(self) -> dict[str, Any]: ...
