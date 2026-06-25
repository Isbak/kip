from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class AbstractNormalizer(Protocol):
    """Normalizes a single field value. Returns the normalized value."""

    async def normalize(self, value: Any) -> Any: ...
