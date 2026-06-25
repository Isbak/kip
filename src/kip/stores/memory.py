from kip.domain.canonical import CanonicalRecord
from kip.domain.evidence import EvidencePackage
from kip.domain.record import SourceRecord


class InMemoryKIPStore:
    """In-memory store for tests and small deployments."""

    def __init__(self) -> None:
        self._records: dict[str, SourceRecord] = {}
        self._canonical: dict[str, CanonicalRecord] = {}
        self._evidence: dict[str, EvidencePackage] = {}

    async def save_record(self, record: SourceRecord) -> None:
        self._records[record.id] = record

    async def get_record(self, id: str) -> SourceRecord | None:
        return self._records.get(id)

    async def list_records(self, source_id: str | None = None) -> list[SourceRecord]:
        records = list(self._records.values())
        if source_id is not None:
            records = [r for r in records if r.source_id == source_id]
        return records

    async def save_canonical(self, record: CanonicalRecord) -> None:
        self._canonical[record.id] = record

    async def get_canonical(self, id: str) -> CanonicalRecord | None:
        return self._canonical.get(id)

    async def list_canonical(self, domain: str | None = None) -> list[CanonicalRecord]:
        records = list(self._canonical.values())
        if domain is not None:
            records = [r for r in records if r.domain == domain]
        return records

    async def save_evidence(self, pkg: EvidencePackage) -> None:
        self._evidence[pkg.id] = pkg

    async def get_evidence(self, id: str) -> EvidencePackage | None:
        return self._evidence.get(id)

    async def list_evidence(self, domain: str | None = None) -> list[EvidencePackage]:
        pkgs = list(self._evidence.values())
        if domain is not None:
            pkgs = [p for p in pkgs if p.domain == domain]
        return pkgs
