from datetime import datetime
from typing import Any

_FORMATS = [
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%dT%H:%M:%SZ",
    "%Y-%m-%dT%H:%M:%S.%f",
    "%Y-%m-%d %H:%M:%S",
    "%Y-%m-%d",
    "%d/%m/%Y",
    "%m/%d/%Y",
    "%d-%m-%Y",
    "%d.%m.%Y",
]


class TimeNormalizer:
    """
    Parses date/time strings into ISO 8601 format (YYYY-MM-DDTHH:MM:SS).

    Returns the original value unchanged if it cannot be parsed.
    """

    async def normalize(self, value: Any) -> Any:
        if not isinstance(value, str):
            return value
        cleaned = value.strip().rstrip("Z")
        for fmt in _FORMATS:
            try:
                dt = datetime.strptime(cleaned, fmt)  # noqa: DTZ007
                return dt.strftime("%Y-%m-%dT%H:%M:%S")
            except ValueError:
                continue
        return value
