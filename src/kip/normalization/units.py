import re
from typing import Any

_CONVERSIONS: dict[str, tuple[float, str]] = {
    # length → meters
    "km": (1000.0, "m"),
    "cm": (0.01, "m"),
    "mm": (0.001, "m"),
    "ft": (0.3048, "m"),
    "in": (0.0254, "m"),
    "mi": (1609.344, "m"),
    # mass → kg
    "g": (0.001, "kg"),
    "lb": (0.453592, "kg"),
    "oz": (0.0283495, "kg"),
    "t": (1000.0, "kg"),
    # temperature: handled separately
}

_PATTERN = re.compile(r"^\s*([+-]?\d+\.?\d*)\s*([a-zA-Z°]+)\s*$")


class UnitsNormalizer:
    """
    Converts simple numeric+unit strings to SI base units.

    Returns the original value unchanged if it cannot be parsed.
    """

    async def normalize(self, value: Any) -> Any:
        if not isinstance(value, str):
            return value
        m = _PATTERN.match(value)
        if not m:
            return value
        number, unit = float(m.group(1)), m.group(2).lower()
        if unit == "°f" or unit == "f":
            return round((number - 32) * 5 / 9, 6)
        if unit == "°c" or unit == "c":
            return number
        if unit in _CONVERSIONS:
            factor, _ = _CONVERSIONS[unit]
            return round(number * factor, 6)
        return value
