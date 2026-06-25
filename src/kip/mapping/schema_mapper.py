from dataclasses import dataclass
from typing import Any

from ulid import ULID

from kip.domain.canonical import CanonicalRecord
from kip.extraction.base import ExtractionResult


@dataclass(frozen=True)
class FieldMapping:
    """Declares how a single source field maps to the canonical triple."""

    source_field: str
    predicate: str
    object_type: str
    domain: str
    ontology_class: str
    subject_field: str | None = None


class SchemaMapper:
    """
    Maps extraction results to CanonicalRecords using a declared FieldMapping list.

    For each FieldMapping, the mapper produces one CanonicalRecord.
    The subject is taken from subject_field if provided, otherwise falls back to
    a configured default_subject.
    """

    def __init__(
        self,
        field_mappings: list[FieldMapping],
        default_subject: str = "",
    ) -> None:
        self._field_mappings = field_mappings
        self._default_subject = default_subject

    async def map(
        self,
        result: ExtractionResult,
        source_record_id: str,
        entity_id: str | None = None,
    ) -> CanonicalRecord:
        """Produce a CanonicalRecord for the first matching FieldMapping."""
        for fm in self._field_mappings:
            if fm.source_field not in result.fields:
                continue
            subject = (
                str(result.fields.get(fm.subject_field, self._default_subject))
                if fm.subject_field
                else self._default_subject
            )
            return CanonicalRecord(
                id=str(ULID()),
                source_record_id=source_record_id,
                subject=subject or "unknown",
                predicate=fm.predicate,
                object_value=result.fields[fm.source_field],
                object_type=fm.object_type,
                domain=fm.domain,
                ontology_class=fm.ontology_class,
                normalized_fields=result.fields,
                entity_id=entity_id,
                confidence_score=result.confidence_score,
            )
        return CanonicalRecord(
            id=str(ULID()),
            source_record_id=source_record_id,
            subject=self._default_subject or "unknown",
            predicate="raw",
            object_value=result.fields,
            object_type="json",
            domain="unknown",
            ontology_class="unknown",
            normalized_fields=result.fields,
            entity_id=entity_id,
            confidence_score=result.confidence_score,
        )

    async def map_all(
        self,
        result: ExtractionResult,
        source_record_id: str,
        entity_id: str | None = None,
    ) -> list[CanonicalRecord]:
        """Produce one CanonicalRecord per FieldMapping that has a matching field."""
        records: list[CanonicalRecord] = []
        for fm in self._field_mappings:
            if fm.source_field not in result.fields:
                continue
            subject = (
                str(result.fields.get(fm.subject_field, self._default_subject))
                if fm.subject_field
                else self._default_subject
            )
            records.append(
                CanonicalRecord(
                    id=str(ULID()),
                    source_record_id=source_record_id,
                    subject=subject or "unknown",
                    predicate=fm.predicate,
                    object_value=result.fields[fm.source_field],
                    object_type=fm.object_type,
                    domain=fm.domain,
                    ontology_class=fm.ontology_class,
                    normalized_fields=result.fields,
                    entity_id=entity_id,
                    confidence_score=result.confidence_score,
                )
            )
        return records

    def describe(self) -> dict[str, Any]:
        return {
            "field_mappings": [
                {
                    "source_field": fm.source_field,
                    "predicate": fm.predicate,
                    "domain": fm.domain,
                    "ontology_class": fm.ontology_class,
                }
                for fm in self._field_mappings
            ]
        }
