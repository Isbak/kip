"""Unit tests for KIPMCPServer using the FastMCP public API."""

from kip.connectors.csv import CSVConnector
from kip.extraction.structured import StructuredExtractor
from kip.mapping.schema_mapper import FieldMapping, SchemaMapper
from kip.mcp.server import KIPMCPServer
from kip.pipeline.builder import PipelineConfig
from kip.stores.memory import InMemoryKIPStore

CSV_DATA = "product_id,name\nP001,Widget\nP002,Gadget\n"


def make_server() -> tuple[KIPMCPServer, InMemoryKIPStore]:
    store = InMemoryKIPStore()
    mapper = SchemaMapper(
        field_mappings=[
            FieldMapping(
                "name",
                "has_name",
                "string",
                "product",
                "Product.name",
                subject_field="product_id",
            ),
        ],
    )
    config = PipelineConfig(
        name="test-pipeline",
        connector=CSVConnector(source_id="csv", content=CSV_DATA),
        extractor=StructuredExtractor(),
        mapper=mapper,
    )
    server = KIPMCPServer(store=store, pipelines=[config], name="kip-test")
    return server, store


async def test_list_tools_registered() -> None:
    server, _ = make_server()
    tools = await server._mcp.list_tools()
    names = {t.name for t in tools}
    assert "list_sources" in names
    assert "run_pipeline" in names
    assert "list_evidence" in names
    assert "get_pipeline_status" in names


async def test_list_sources() -> None:
    server, _ = make_server()
    result = await server._mcp.call_tool("list_sources", {})
    assert result.structured_content is not None
    sources = result.structured_content.get("result", result.structured_content)
    assert len(sources) == 1


async def test_run_pipeline() -> None:
    server, _ = make_server()
    result = await server._mcp.call_tool("run_pipeline", {"pipeline_name": "test-pipeline"})
    data = result.structured_content.get("result", result.structured_content)
    assert data["success"] is True
    assert data["records_fetched"] == 2


async def test_run_pipeline_unknown() -> None:
    server, _ = make_server()
    result = await server._mcp.call_tool("run_pipeline", {"pipeline_name": "nonexistent"})
    data = result.structured_content.get("result", result.structured_content)
    assert "error" in data


async def test_list_evidence_after_run() -> None:
    server, _ = make_server()
    await server._mcp.call_tool("run_pipeline", {"pipeline_name": "test-pipeline"})
    result = await server._mcp.call_tool("list_evidence", {})
    data = result.structured_content.get("result", result.structured_content)
    assert len(data) == 2


async def test_list_evidence_domain_filter() -> None:
    server, _ = make_server()
    await server._mcp.call_tool("run_pipeline", {"pipeline_name": "test-pipeline"})
    result = await server._mcp.call_tool("list_evidence", {"domain": "finance"})
    data = result.structured_content.get("result", result.structured_content)
    assert len(data) == 0


async def test_get_pipeline_status() -> None:
    server, _ = make_server()
    result = await server._mcp.call_tool("get_pipeline_status", {"pipeline_name": "test-pipeline"})
    data = result.structured_content.get("result", result.structured_content)
    assert "total_evidence_packages" in data


async def test_get_pipeline_status_unknown() -> None:
    server, _ = make_server()
    result = await server._mcp.call_tool("get_pipeline_status", {"pipeline_name": "x"})
    data = result.structured_content.get("result", result.structured_content)
    assert "error" in data


def test_register_pipeline() -> None:
    store = InMemoryKIPStore()
    server = KIPMCPServer(store=store, name="kip-test")
    mapper = SchemaMapper(
        field_mappings=[FieldMapping("name", "has_name", "string", "entity", "E.name")],
    )
    config = PipelineConfig(
        name="new-pipeline",
        connector=CSVConnector(source_id="csv", content="name\nAlice\n"),
        extractor=StructuredExtractor(),
        mapper=mapper,
    )
    server.register_pipeline(config)
    assert "new-pipeline" in server._pipelines
