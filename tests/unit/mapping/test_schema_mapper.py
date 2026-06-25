from ulid import ULID

from kip.extraction.base import ExtractionResult
from kip.mapping.schema_mapper import FieldMapping, SchemaMapper


def make_result(fields: dict, confidence: float = 1.0) -> ExtractionResult:
    return ExtractionResult(record_id=str(ULID()), fields=fields, confidence_score=confidence)


async def test_basic_mapping() -> None:
    mapper = SchemaMapper(
        field_mappings=[
            FieldMapping(
                source_field="revenue",
                predicate="has_revenue",
                object_type="float",
                domain="finance",
                ontology_class="Company.revenue",
            )
        ],
        default_subject="Company",
    )
    result = make_result({"revenue": 1_000_000.0})
    canonical = await mapper.map(result, source_record_id=str(ULID()))
    assert canonical.predicate == "has_revenue"
    assert canonical.object_value == 1_000_000.0
    assert canonical.domain == "finance"


async def test_subject_from_field() -> None:
    mapper = SchemaMapper(
        field_mappings=[
            FieldMapping(
                source_field="name",
                predicate="has_name",
                object_type="string",
                domain="entity",
                ontology_class="Entity.name",
                subject_field="name",
            )
        ],
    )
    result = make_result({"name": "Acme Corp"})
    canonical = await mapper.map(result, source_record_id=str(ULID()))
    assert canonical.subject == "Acme Corp"


async def test_map_all_produces_one_record_per_mapping() -> None:
    mapper = SchemaMapper(
        field_mappings=[
            FieldMapping("name", "has_name", "string", "entity", "Entity.name"),
            FieldMapping("revenue", "has_revenue", "float", "finance", "Company.revenue"),
        ],
        default_subject="Company",
    )
    result = make_result({"name": "Acme", "revenue": 500.0})
    records = await mapper.map_all(result, source_record_id=str(ULID()))
    assert len(records) == 2
    predicates = {r.predicate for r in records}
    assert "has_name" in predicates
    assert "has_revenue" in predicates


async def test_no_matching_field_returns_raw() -> None:
    fm = FieldMapping("revenue", "has_revenue", "float", "finance", "Company.revenue")
    mapper = SchemaMapper(field_mappings=[fm], default_subject="X")
    result = make_result({"name": "Alice"})
    canonical = await mapper.map(result, source_record_id=str(ULID()))
    assert canonical.predicate == "raw"


async def test_describe() -> None:
    fm = FieldMapping("revenue", "has_revenue", "float", "finance", "Company.revenue")
    mapper = SchemaMapper(field_mappings=[fm])
    desc = mapper.describe()
    assert len(desc["field_mappings"]) == 1
    assert desc["field_mappings"][0]["predicate"] == "has_revenue"
