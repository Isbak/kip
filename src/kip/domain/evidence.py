from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, field_validator

from kip.domain.enums import utcnow


class EvidencePackage(BaseModel, frozen=True):
    """
    HGKP-ready output produced by KIP.

    Fields match hgkp.ApprovalEngine.submit_candidate() signature so callers
    can unpack this directly into the HGKP approval workflow.
    """

    id: str = Field(min_length=1)
    canonical_record_id: str = Field(min_length=1)
    subject: str = Field(min_length=1)
    predicate: str = Field(min_length=1)
    object_value: Any
    object_type: str = Field(min_length=1)
    domain: str = Field(min_length=1)
    ontology_class: str = Field(min_length=1)
    source_uri: str = Field(min_length=1)
    extraction_method: str = Field(min_length=1)
    confidence_score: float = Field(ge=0.0, le=1.0)
    provenance: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=utcnow)

    @field_validator("confidence_score")
    @classmethod
    def score_in_range(cls, v: float) -> float:
        if not 0.0 <= v <= 1.0:
            raise ValueError("confidence_score must be between 0 and 1")
        return v

    def to_hgkp_kwargs(self) -> dict[str, Any]:
        """Return kwargs suitable for hgkp.ApprovalEngine.submit_candidate()."""
        return {
            "subject": self.subject,
            "predicate": self.predicate,
            "object_value": self.object_value,
            "object_type": self.object_type,
            "domain": self.domain,
            "ontology_class": self.ontology_class,
            "provenance": self.provenance,
        }
