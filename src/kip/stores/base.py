from typing import Protocol, runtime_checkable

from kip.domain.canonical import CanonicalRecord
from kip.domain.evidence import EvidencePackage
from kip.domain.record import SourceRecord


@runtime_checkable
class AbstractKIPStore(Protocol):
    """
    Storage interface for KIP pipeline artifacts.

    All implementations must be async. For tests use InMemoryKIPStore.
    For production, implement this Protocol with your preferred backend.
    """

    async def save_record(self, record: SourceRecord) -> None: ...

    async def get_record(self, id: str) -> SourceRecord | None: ...

    async def list_records(self, source_id: str | None = None) -> list[SourceRecord]: ...

    async def save_canonical(self, record: CanonicalRecord) -> None: ...

    async def get_canonical(self, id: str) -> CanonicalRecord | None: ...

    async def list_canonical(self, domain: str | None = None) -> list[CanonicalRecord]: ...

    async def save_evidence(self, pkg: EvidencePackage) -> None: ...

    async def get_evidence(self, id: str) -> EvidencePackage | None: ...

    async def list_evidence(self, domain: str | None = None) -> list[EvidencePackage]: ...
