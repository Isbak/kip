import pytest
from pydantic import ValidationError
from ulid import ULID

from kip.domain.canonical import CanonicalRecord
from kip.domain.enums import SourceType
from kip.domain.evidence import EvidencePackage
from kip.domain.record import SourceRecord
from kip.domain.source import SourceConfig


def make_ulid() -> str:
    return str(ULID())


def test_source_config_frozen() -> None:
    cfg = SourceConfig(id=make_ulid(), name="src", source_type=SourceType.CSV)
    with pytest.raises(ValidationError):
        cfg.name = "other"  # type: ignore[misc]


def test_source_config_blank_name_rejected() -> None:
    with pytest.raises(ValueError):
        SourceConfig(id=make_ulid(), name="   ", source_type=SourceType.CSV)


def test_source_record_frozen() -> None:
    r = SourceRecord(
        id=make_ulid(), source_id="s", raw_data={}, source_uri="u", source_type=SourceType.CSV
    )
    with pytest.raises(ValidationError):
        r.source_id = "other"  # type: ignore[misc]


def test_canonical_record_confidence_bounds() -> None:
    with pytest.raises(ValueError):
        CanonicalRecord(
            id=make_ulid(),
            source_record_id=make_ulid(),
            subject="x",
            predicate="p",
            object_value="v",
            object_type="string",
            domain="d",
            ontology_class="D.p",
            confidence_score=1.5,
        )


def test_evidence_package_frozen() -> None:
    pkg = EvidencePackage(
        id=make_ulid(),
        canonical_record_id=make_ulid(),
        subject="x",
        predicate="p",
        object_value="v",
        object_type="string",
        domain="d",
        ontology_class="D.p",
        source_uri="u",
        extraction_method="kip:csv",
        confidence_score=0.9,
    )
    with pytest.raises(ValidationError):
        pkg.subject = "y"  # type: ignore[misc]


def test_evidence_package_to_hgkp_kwargs() -> None:
    pkg = EvidencePackage(
        id=make_ulid(),
        canonical_record_id=make_ulid(),
        subject="ProductX",
        predicate="has_capability",
        object_value="realtime-sync",
        object_type="string",
        domain="product",
        ontology_class="Product.capability",
        source_uri="u",
        extraction_method="kip:csv",
        confidence_score=0.9,
    )
    kwargs = pkg.to_hgkp_kwargs()
    assert kwargs["subject"] == "ProductX"
    assert kwargs["predicate"] == "has_capability"
    assert "provenance" in kwargs
