"""
Knowledge Integration Platform (KIP)

Connect. Normalize. Resolve. Synchronize.

KIP connects enterprise systems, extracts structured information, resolves
identities across sources, and produces normalized knowledge ready for
governance by HGKP and reasoning by HRP.
"""

from kip.connectors import AbstractConnector, CSVConnector, JSONConnector
from kip.domain import (
    CanonicalRecord,
    ConnectorState,
    EvidencePackage,
    ExtractionMethod,
    NormalizationKind,
    PipelineStage,
    ResolutionStrategy,
    SourceConfig,
    SourceRecord,
    SourceType,
    utcnow,
)
from kip.extraction import AbstractExtractor, ExtractionResult, StructuredExtractor
from kip.mapping import AbstractMapper, FieldMapping, SchemaMapper
from kip.mcp import KIPMCPServer
from kip.normalization import (
    AbstractNormalizer,
    CurrencyNormalizer,
    EnumNormalizer,
    TimeNormalizer,
    UnitsNormalizer,
)
from kip.pipeline import PipelineConfig, PipelineResult, PipelineRunner
from kip.resolution import AbstractResolver, DeterministicResolver, MatchResult
from kip.stores import AbstractKIPStore, InMemoryKIPStore

__all__ = [
    # connectors
    "AbstractConnector",
    # extraction
    "AbstractExtractor",
    # stores
    "AbstractKIPStore",
    # mapping
    "AbstractMapper",
    # normalization
    "AbstractNormalizer",
    # resolution
    "AbstractResolver",
    "CSVConnector",
    # domain
    "CanonicalRecord",
    "ConnectorState",
    "CurrencyNormalizer",
    "DeterministicResolver",
    "EnumNormalizer",
    "EvidencePackage",
    "ExtractionMethod",
    "ExtractionResult",
    "FieldMapping",
    "InMemoryKIPStore",
    "JSONConnector",
    # mcp
    "KIPMCPServer",
    "MatchResult",
    "NormalizationKind",
    # pipeline
    "PipelineConfig",
    "PipelineResult",
    "PipelineRunner",
    "PipelineStage",
    "ResolutionStrategy",
    "SchemaMapper",
    "SourceConfig",
    "SourceRecord",
    "SourceType",
    "StructuredExtractor",
    "TimeNormalizer",
    "UnitsNormalizer",
    "utcnow",
]
