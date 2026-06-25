"""Full pipeline integration test: CSV → normalize → resolve → map → evidence."""

from kip.connectors.csv import CSVConnector
from kip.extraction.structured import StructuredExtractor
from kip.mapping.schema_mapper import FieldMapping, SchemaMapper
from kip.normalization.time import TimeNormalizer
from kip.pipeline.builder import PipelineConfig
from kip.pipeline.runner import PipelineRunner
from kip.resolution.deterministic import DeterministicResolver
from kip.stores.memory import InMemoryKIPStore

CSV_DATA = """\
company_name,founded,revenue
Acme Corp,2000-01-15,1500000
Beta Inc,1995-06-30,3000000
Acme Corp,2000-01-15,1600000
"""


async def test_full_pipeline_produces_evidence() -> None:
    store = InMemoryKIPStore()
    runner = PipelineRunner(store)

    connector = CSVConnector(source_id="companies", content=CSV_DATA)
    extractor = StructuredExtractor(
        field_map={"company_name": "name"},
        drop_fields=set(),
    )
    mapper = SchemaMapper(
        field_mappings=[
            FieldMapping(
                source_field="revenue",
                predicate="has_revenue",
                object_type="float",
                domain="finance",
                ontology_class="Company.revenue",
                subject_field="name",
            ),
        ],
    )
    resolver = DeterministicResolver(key_fields=["name"])

    config = PipelineConfig(
        name="companies-pipeline",
        connector=connector,
        extractor=extractor,
        mapper=mapper,
        normalizers={"founded": TimeNormalizer()},
        resolver=resolver,
    )

    result = await runner.run(config)

    assert result.success
    assert result.records_fetched == 3
    assert result.records_normalized == 3
    assert len(result.evidence_packages) == 3

    evidence = await store.list_evidence()
    assert len(evidence) == 3
    domains = {e.domain for e in evidence}
    assert "finance" in domains


async def test_pipeline_deduplicates_via_resolver() -> None:
    store = InMemoryKIPStore()
    runner = PipelineRunner(store)

    connector = CSVConnector(source_id="companies", content=CSV_DATA)
    extractor = StructuredExtractor(field_map={"company_name": "name"})
    mapper = SchemaMapper(
        field_mappings=[
            FieldMapping(
                "revenue",
                "has_revenue",
                "float",
                "finance",
                "Company.revenue",
                subject_field="name",
            ),
        ],
    )
    resolver = DeterministicResolver(key_fields=["name"])

    config = PipelineConfig(
        name="dedup-test",
        connector=connector,
        extractor=extractor,
        mapper=mapper,
        resolver=resolver,
    )
    await runner.run(config)

    canonical_records = await store.list_canonical()
    entity_ids = {r.entity_id for r in canonical_records}

    assert "Acme Corp" in {r.subject for r in canonical_records}
    assert len(entity_ids) == 2  # Acme Corp + Beta Inc (Acme appears twice, same entity_id)
