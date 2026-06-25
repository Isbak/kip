from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from kip.domain.enums import SourceType, utcnow


class SourceRecord(BaseModel, frozen=True):
    """Raw data unit extracted from a connector. Immutable after creation."""

    id: str = Field(min_length=1)
    source_id: str = Field(min_length=1)
    raw_data: dict[str, Any]
    source_uri: str = Field(min_length=1)
    source_type: SourceType
    extracted_at: datetime = Field(default_factory=utcnow)
