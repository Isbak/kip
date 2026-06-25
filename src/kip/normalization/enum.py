from typing import Any


class EnumNormalizer:
    """
    Maps raw string values to canonical enum values via a lookup table.

    All keys are matched case-insensitively and with leading/trailing whitespace stripped.
    Returns the original value unchanged if not found in the map.
    """

    def __init__(self, mapping: dict[str, str]) -> None:
        self._mapping = {k.strip().lower(): v for k, v in mapping.items()}

    async def normalize(self, value: Any) -> Any:
        if not isinstance(value, str):
            return value
        return self._mapping.get(value.strip().lower(), value)
