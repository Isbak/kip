from kip.normalization.enum import EnumNormalizer


async def test_basic_mapping() -> None:
    n = EnumNormalizer({"active": "ACTIVE", "inactive": "INACTIVE"})
    assert await n.normalize("active") == "ACTIVE"


async def test_case_insensitive() -> None:
    n = EnumNormalizer({"active": "ACTIVE"})
    assert await n.normalize("ACTIVE") == "ACTIVE"
    assert await n.normalize("Active") == "ACTIVE"


async def test_whitespace_stripped() -> None:
    n = EnumNormalizer({"active": "ACTIVE"})
    assert await n.normalize("  active  ") == "ACTIVE"


async def test_unmapped_passthrough() -> None:
    n = EnumNormalizer({"active": "ACTIVE"})
    assert await n.normalize("pending") == "pending"


async def test_non_string_passthrough() -> None:
    n = EnumNormalizer({"1": "ONE"})
    assert await n.normalize(42) == 42
