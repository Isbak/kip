from datetime import datetime

from kip.domain.enums import (
    ConnectorState,
    ExtractionMethod,
    NormalizationKind,
    PipelineStage,
    ResolutionStrategy,
    SourceType,
    utcnow,
)


def test_utcnow_is_naive() -> None:
    dt = utcnow()
    assert isinstance(dt, datetime)
    assert dt.tzinfo is None


def test_source_type_values() -> None:
    assert SourceType.CSV == "csv"
    assert SourceType.SQL == "sql"
    assert SourceType.REST == "rest"
    assert SourceType.JSON == "json"


def test_connector_state_values() -> None:
    assert ConnectorState.DISCONNECTED == "disconnected"
    assert ConnectorState.CONNECTED == "connected"


def test_extraction_method_values() -> None:
    assert ExtractionMethod.STRUCTURED == "structured"
    assert ExtractionMethod.LLM == "llm"


def test_normalization_kind_values() -> None:
    assert NormalizationKind.UNITS == "units"
    assert NormalizationKind.TIME == "time"
    assert NormalizationKind.CURRENCY == "currency"


def test_resolution_strategy_values() -> None:
    assert ResolutionStrategy.DETERMINISTIC == "deterministic"
    assert ResolutionStrategy.FUZZY == "fuzzy"


def test_pipeline_stage_values() -> None:
    assert PipelineStage.CONNECT == "connect"
    assert PipelineStage.PACKAGE == "package"
