from ulid import ULID

from kip.domain.canonical import CanonicalRecord
from kip.domain.enums import SourceType
from kip.domain.evidence import EvidencePackage
from kip.domain.record import SourceRecord
from kip.stores.memory import InMemoryKIPStore


def make_record(source_id: str = "s") -> SourceRecord:
    return SourceRecord(
        id=str(ULID()),
        source_id=source_id,
        raw_data={"x": 1},
        source_uri="u",
        source_type=SourceType.CSV,
    )


def make_canonical(source_record_id: str, domain: str = "d") -> CanonicalRecord:
    return CanonicalRecord(
        id=str(ULID()),
        source_record_id=source_record_id,
        subject="X",
        predicate="p",
        object_value="v",
        object_type="string",
        domain=domain,
        ontology_class="D.p",
        confidence_score=0.9,
    )


def make_evidence(canonical_id: str, domain: str = "d") -> EvidencePackage:
    return EvidencePackage(
        id=str(ULID()),
        canonical_record_id=canonical_id,
        subject="X",
        predicate="p",
        object_value="v",
        object_type="string",
        domain=domain,
        ontology_class="D.p",
        source_uri="u",
        extraction_method="kip:csv",
        confidence_score=0.9,
    )


async def test_save_and_get_record() -> None:
    store = InMemoryKIPStore()
    r = make_record()
    await store.save_record(r)
    assert await store.get_record(r.id) == r


async def test_get_missing_record() -> None:
    store = InMemoryKIPStore()
    assert await store.get_record("nope") is None


async def test_list_records_filtered() -> None:
    store = InMemoryKIPStore()
    r1, r2 = make_record("s1"), make_record("s2")
    await store.save_record(r1)
    await store.save_record(r2)
    assert len(await store.list_records(source_id="s1")) == 1


async def test_save_and_list_evidence_domain_filter() -> None:
    store = InMemoryKIPStore()
    r = make_record()
    c1 = make_canonical(r.id, "product")
    c2 = make_canonical(r.id, "finance")
    e1, e2 = make_evidence(c1.id, "product"), make_evidence(c2.id, "finance")
    await store.save_evidence(e1)
    await store.save_evidence(e2)
    product_only = await store.list_evidence(domain="product")
    assert len(product_only) == 1
    assert product_only[0].domain == "product"
