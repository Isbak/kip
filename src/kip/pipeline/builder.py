from dataclasses import dataclass, field
from typing import Any

from kip.connectors.base import AbstractConnector
from kip.extraction.base import AbstractExtractor
from kip.mapping.base import AbstractMapper
from kip.normalization.base import AbstractNormalizer
from kip.resolution.base import AbstractResolver


@dataclass
class PipelineConfig:
    """
    Declarative pipeline definition.

    Pass this to PipelineRunner to execute the full ingestion chain.
    normalizers: dict mapping field name → normalizer to apply to that field.
    """

    name: str
    connector: AbstractConnector
    extractor: AbstractExtractor
    mapper: AbstractMapper
    normalizers: dict[str, AbstractNormalizer] = field(default_factory=dict)
    resolver: AbstractResolver | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
