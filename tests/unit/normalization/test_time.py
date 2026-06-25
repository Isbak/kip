import pytest

from kip.normalization.time import TimeNormalizer


@pytest.fixture
def normalizer() -> TimeNormalizer:
    return TimeNormalizer()


async def test_iso_date(normalizer: TimeNormalizer) -> None:
    assert await normalizer.normalize("2024-01-15") == "2024-01-15T00:00:00"


async def test_iso_datetime(normalizer: TimeNormalizer) -> None:
    assert await normalizer.normalize("2024-01-15T10:30:00") == "2024-01-15T10:30:00"


async def test_iso_with_z(normalizer: TimeNormalizer) -> None:
    assert await normalizer.normalize("2024-01-15T10:30:00Z") == "2024-01-15T10:30:00"


async def test_slash_format_dmy(normalizer: TimeNormalizer) -> None:
    assert await normalizer.normalize("15/01/2024") == "2024-01-15T00:00:00"


async def test_unparseable_passthrough(normalizer: TimeNormalizer) -> None:
    assert await normalizer.normalize("not-a-date") == "not-a-date"


async def test_non_string_passthrough(normalizer: TimeNormalizer) -> None:
    assert await normalizer.normalize(42) == 42
