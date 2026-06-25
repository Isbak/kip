import pytest

from kip.normalization.units import UnitsNormalizer


@pytest.fixture
def normalizer() -> UnitsNormalizer:
    return UnitsNormalizer()


async def test_kilometers_to_meters(normalizer: UnitsNormalizer) -> None:
    assert await normalizer.normalize("5km") == 5000.0


async def test_centimeters_to_meters(normalizer: UnitsNormalizer) -> None:
    assert await normalizer.normalize("100cm") == 1.0


async def test_feet_to_meters(normalizer: UnitsNormalizer) -> None:
    result = await normalizer.normalize("1ft")
    assert abs(result - 0.3048) < 1e-6


async def test_grams_to_kg(normalizer: UnitsNormalizer) -> None:
    assert await normalizer.normalize("500g") == 0.5


async def test_fahrenheit_to_celsius(normalizer: UnitsNormalizer) -> None:
    result = await normalizer.normalize("32°F")
    assert abs(result - 0.0) < 1e-6


async def test_unknown_unit_passthrough(normalizer: UnitsNormalizer) -> None:
    assert await normalizer.normalize("42widgets") == "42widgets"


async def test_non_string_passthrough(normalizer: UnitsNormalizer) -> None:
    assert await normalizer.normalize(42) == 42
    assert await normalizer.normalize(None) is None
