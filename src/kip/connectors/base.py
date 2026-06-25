from collections.abc import AsyncIterator
from typing import Any, Protocol, runtime_checkable

from kip.domain.record import SourceRecord


@runtime_checkable
class AbstractConnector(Protocol):
    """
    Protocol for all KIP source connectors.

    fetch() is a sync method returning an AsyncIterator so it can be called
    without await while still yielding records lazily.
    """

    @property
    def source_id(self) -> str: ...

    async def connect(self) -> None: ...

    async def disconnect(self) -> None: ...

    def fetch(self, **kwargs: Any) -> AsyncIterator[SourceRecord]: ...

    async def health_check(self) -> bool: ...
