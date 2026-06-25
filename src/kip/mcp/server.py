from typing import Any

import structlog
from fastmcp import FastMCP

from kip.pipeline.builder import PipelineConfig
from kip.pipeline.runner import PipelineRunner
from kip.stores.base import AbstractKIPStore

logger = structlog.get_logger(__name__)


class KIPMCPServer:
    """
    MCP server exposing KIP pipeline operations to AI agents.

    Start with server.run() to listen on stdio.
    """

    def __init__(
        self,
        store: AbstractKIPStore,
        pipelines: list[PipelineConfig] | None = None,
        name: str = "kip",
    ) -> None:
        self._store = store
        self._pipelines: dict[str, PipelineConfig] = {p.name: p for p in (pipelines or [])}
        self._runner = PipelineRunner(store)
        self._mcp = FastMCP(name)
        self._register_tools()

    def _register_tools(self) -> None:
        mcp = self._mcp
        store = self._store
        pipelines = self._pipelines
        runner = self._runner

        @mcp.tool()
        async def list_sources() -> list[dict[str, Any]]:
            """List all registered pipeline source configurations."""
            return [
                {
                    "name": p.name,
                    "source_type": p.connector.source_id,
                    "metadata": p.metadata,
                }
                for p in pipelines.values()
            ]

        @mcp.tool()
        async def run_pipeline(pipeline_name: str) -> dict[str, Any]:
            """Trigger a pipeline run by name. Returns a summary of the run."""
            cfg = pipelines.get(pipeline_name)
            if cfg is None:
                return {"error": f"Pipeline '{pipeline_name}' not found"}
            result = await runner.run(cfg)
            return {
                "pipeline": result.pipeline_name,
                "records_fetched": result.records_fetched,
                "records_normalized": result.records_normalized,
                "evidence_packages": len(result.evidence_packages),
                "warnings": result.warnings,
                "errors": result.errors,
                "success": result.success,
            }

        @mcp.tool()
        async def list_evidence(domain: str | None = None) -> list[dict[str, Any]]:
            """Query produced EvidencePackages, optionally filtered by domain."""
            pkgs = await store.list_evidence(domain=domain)
            return [
                {
                    "id": p.id,
                    "subject": p.subject,
                    "predicate": p.predicate,
                    "object_value": p.object_value,
                    "domain": p.domain,
                    "confidence_score": p.confidence_score,
                    "source_uri": p.source_uri,
                }
                for p in pkgs
            ]

        @mcp.tool()
        async def get_pipeline_status(pipeline_name: str) -> dict[str, Any]:
            """Return evidence count and store stats for a pipeline."""
            if pipeline_name not in pipelines:
                return {"error": f"Pipeline '{pipeline_name}' not found"}
            all_evidence = await store.list_evidence()
            return {
                "pipeline": pipeline_name,
                "total_evidence_packages": len(all_evidence),
            }

    def register_pipeline(self, config: PipelineConfig) -> None:
        self._pipelines[config.name] = config

    def run(self) -> None:
        self._mcp.run()
