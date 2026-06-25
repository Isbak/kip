from ulid import ULID

from kip.domain.enums import SourceType
from kip.domain.record import SourceRecord
from kip.extraction.structured import StructuredExtractor


def make_record(data: dict) -> SourceRecord:
    return SourceRecord(
        id=str(ULID()),
        source_id="s",
        raw_data=data,
        source_uri="u",
        source_type=SourceType.CSV,
    )


async def test_passthrough() -> None:
    extractor = StructuredExtractor()
    r = make_record({"name": "Alice", "age": "30"})
    result = await extractor.extract(r)
    assert result.fields == {"name": "Alice", "age": "30"}
    assert result.record_id == r.id
    assert result.confidence_score == 1.0


async def test_field_map() -> None:
    extractor = StructuredExtractor(field_map={"full_name": "name"})
    r = make_record({"full_name": "Alice", "age": "30"})
    result = await extractor.extract(r)
    assert "name" in result.fields
    assert "full_name" not in result.fields


async def test_drop_fields() -> None:
    extractor = StructuredExtractor(drop_fields={"internal_id"})
    r = make_record({"name": "Alice", "internal_id": "xyz"})
    result = await extractor.extract(r)
    assert "internal_id" not in result.fields
    assert "name" in result.fields
