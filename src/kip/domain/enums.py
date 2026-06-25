from datetime import UTC, datetime
from enum import StrEnum


class SourceType(StrEnum):
    SQL = "sql"
    REST = "rest"
    GRAPHQL = "graphql"
    CSV = "csv"
    JSON = "json"
    XML = "xml"
    PDF = "pdf"
    MARKDOWN = "markdown"
    EXCEL = "excel"
    SHAREPOINT = "sharepoint"
    CONFLUENCE = "confluence"
    KAFKA = "kafka"
    MQTT = "mqtt"
    CLOUD_STORAGE = "cloud_storage"


class ConnectorState(StrEnum):
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    ERROR = "error"


class ExtractionMethod(StrEnum):
    STRUCTURED = "structured"
    LLM = "llm"
    RULE = "rule"
    OCR = "ocr"


class NormalizationKind(StrEnum):
    UNITS = "units"
    TIME = "time"
    CURRENCY = "currency"
    ENUM = "enum"
    LOCATION = "location"
    IDENTIFIER = "identifier"


class ResolutionStrategy(StrEnum):
    DETERMINISTIC = "deterministic"
    FUZZY = "fuzzy"
    EMBEDDING = "embedding"
    COMPOSITE = "composite"


class PipelineStage(StrEnum):
    CONNECT = "connect"
    EXTRACT = "extract"
    NORMALIZE = "normalize"
    RESOLVE = "resolve"
    MAP = "map"
    VALIDATE = "validate"
    PACKAGE = "package"


def utcnow() -> datetime:
    """Return current UTC time as a naive datetime (no tzinfo)."""
    return datetime.now(tz=UTC).replace(tzinfo=None)
