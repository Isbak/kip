from kip.domain.record import SourceRecord
from kip.extraction.base import ExtractionResult


class StructuredExtractor:
    """
    Passes raw_data through as-is for structured sources (CSV, JSON, SQL).

    Optionally renames or drops fields via a field_map.
    field_map: {source_field: canonical_field} — unmapped fields are kept as-is.
    drop_fields: field names to exclude from the result.
    """

    def __init__(
        self,
        field_map: dict[str, str] | None = None,
        drop_fields: set[str] | None = None,
    ) -> None:
        self._field_map = field_map or {}
        self._drop_fields = drop_fields or set()

    async def extract(self, record: SourceRecord) -> ExtractionResult:
        fields = {
            self._field_map.get(k, k): v
            for k, v in record.raw_data.items()
            if k not in self._drop_fields
        }
        return ExtractionResult(
            record_id=record.id,
            fields=fields,
            confidence_score=1.0,
        )
