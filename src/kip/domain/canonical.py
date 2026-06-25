from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator

from kip.domain.enums import utcnow


class CanonicalRecord(BaseModel):
    """Normalized, schema-mapped form of a SourceRecord."""

    id: str = Field(min_length=1)
    source_record_id: str = Field(min_length=1)
    subject: str = Field(min_length=1)
    predicate: str = Field(min_length=1)
    object_value: Any
    object_type: str = Field(min_length=1)
    domain: str = Field(min_length=1)
    ontology_class: str = Field(min_length=1)
    normalized_fields: dict[str, Any] = Field(default_factory=dict)
    entity_id: str | None = None
    confidence_score: float = Field(ge=0.0, le=1.0)
    created_at: datetime = Field(default_factory=utcnow)

    @field_validator("confidence_score")
    @classmethod
    def score_in_range(cls, v: float) -> float:
        if not 0.0 <= v <= 1.0:
            raise ValueError("confidence_score must be between 0 and 1")
        return v
