"""
KIP Quickstart — CSV → EvidencePackage

Run:
    uv run python examples/quickstart.py
"""

import asyncio

from kip import (
    CSVConnector,
    DeterministicResolver,
    FieldMapping,
    InMemoryKIPStore,
    PipelineConfig,
    PipelineRunner,
    SchemaMapper,
    StructuredExtractor,
    TimeNormalizer,
)

CSV_DATA = """\
product_id,product_name,launched_date,price_usd
P001,Gadget Pro,2022-03-10,299.99
P002,Widget Lite,2021-07-22,49.99
P003,Gadget Pro,2022-03-10,299.99
"""


async def main() -> None:
    store = InMemoryKIPStore()
    runner = PipelineRunner(store)

    config = PipelineConfig(
        name="products",
        connector=CSVConnector(source_id="products-csv", content=CSV_DATA),
        extractor=StructuredExtractor(
            field_map={"product_name": "name", "price_usd": "price"},
        ),
        mapper=SchemaMapper(
            field_mappings=[
                FieldMapping(
                    source_field="name",
                    predicate="has_name",
                    object_type="string",
                    domain="product",
                    ontology_class="Product.name",
                    subject_field="product_id",
                ),
                FieldMapping(
                    source_field="price",
                    predicate="has_price",
                    object_type="float",
                    domain="product",
                    ontology_class="Product.price",
                    subject_field="product_id",
                ),
            ],
            default_subject="unknown",
        ),
        normalizers={"launched_date": TimeNormalizer()},
        resolver=DeterministicResolver(key_fields=["product_id"]),
    )

    result = await runner.run(config)
    print(f"Pipeline: {result.pipeline_name}")
    print(f"  Fetched:    {result.records_fetched} records")
    print(f"  Normalized: {result.records_normalized} records")
    print(f"  Evidence:   {len(result.evidence_packages)} packages")

    print("\nEvidence packages (ready for HGKP):")
    for pkg in result.evidence_packages:
        print(f"  [{pkg.subject}] {pkg.predicate} = {pkg.object_value!r}")
        print(f"    domain={pkg.domain}  confidence={pkg.confidence_score}")
        print(f"    → to_hgkp_kwargs: {list(pkg.to_hgkp_kwargs().keys())}")


if __name__ == "__main__":
    asyncio.run(main())
