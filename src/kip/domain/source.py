from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator

from kip.domain.enums import SourceType, utcnow


class SourceConfig(BaseModel, frozen=True):
    """Immutable configuration for a connector instance."""

    id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    source_type: SourceType
    connection_params: dict[str, Any] = Field(default_factory=dict)
    extraction_config: dict[str, Any] = Field(default_factory=dict)
    tags: tuple[str, ...] = Field(default_factory=tuple)
    created_at: datetime = Field(default_factory=utcnow)

    @field_validator("id", "name")
    @classmethod
    def must_not_be_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("must not be blank")
        return v
