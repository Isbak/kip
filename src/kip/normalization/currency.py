import re
from typing import Any

_SYMBOL_MAP: dict[str, str] = {
    "$": "USD",
    "€": "EUR",
    "£": "GBP",
    "¥": "JPY",
    "₹": "INR",
    "₩": "KRW",
    "₣": "CHF",
}

_PATTERN = re.compile(r"^\s*([€£¥₹₩₣$]?)\s*([+-]?\d[\d,]*\.?\d*)\s*([A-Z]{3})?\s*$")


class CurrencyNormalizer:
    """
    Normalises currency strings to {amount: float, currency: str} dicts.

    Returns the original value unchanged if it cannot be parsed.
    """

    def __init__(self, default_currency: str = "USD") -> None:
        self._default_currency = default_currency

    async def normalize(self, value: Any) -> Any:
        if not isinstance(value, str):
            return value
        m = _PATTERN.match(value)
        if not m:
            return value
        symbol, amount_str, iso = m.group(1), m.group(2), m.group(3)
        amount = float(amount_str.replace(",", ""))
        currency = iso or _SYMBOL_MAP.get(symbol, self._default_currency)
        return {"amount": amount, "currency": currency}
