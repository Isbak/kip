from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

from kip.domain.record import SourceRecord


@dataclass(frozen=True)
class ExtractionResult:
    """Output of an extractor for a single SourceRecord."""

    record_id: str
    fields: dict[str, Any]
    warnings: list[str] = field(default_factory=list)
    confidence_score: float = 1.0


@runtime_checkable
class AbstractExtractor(Protocol):
    async def extract(self, record: SourceRecord) -> ExtractionResult: ...
