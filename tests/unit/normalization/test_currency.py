import pytest

from kip.normalization.currency import CurrencyNormalizer


@pytest.fixture
def normalizer() -> CurrencyNormalizer:
    return CurrencyNormalizer()


async def test_dollar_symbol(normalizer: CurrencyNormalizer) -> None:
    result = await normalizer.normalize("$1500")
    assert result == {"amount": 1500.0, "currency": "USD"}


async def test_euro_symbol(normalizer: CurrencyNormalizer) -> None:
    result = await normalizer.normalize("€2500.50")
    assert result == {"amount": 2500.50, "currency": "EUR"}


async def test_iso_code() -> None:
    n = CurrencyNormalizer(default_currency="EUR")
    result = await n.normalize("1000 GBP")
    assert result == {"amount": 1000.0, "currency": "GBP"}


async def test_commas_in_amount(normalizer: CurrencyNormalizer) -> None:
    result = await normalizer.normalize("$1,500,000")
    assert result == {"amount": 1_500_000.0, "currency": "USD"}


async def test_unparseable_passthrough(normalizer: CurrencyNormalizer) -> None:
    assert await normalizer.normalize("not-money") == "not-money"


async def test_non_string_passthrough(normalizer: CurrencyNormalizer) -> None:
    assert await normalizer.normalize(42) == 42
    assert await normalizer.normalize(None) is None
