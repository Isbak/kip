import pytest

from kip.resolution.fuzzy import FuzzyResolver


async def test_exact_match() -> None:
    r = FuzzyResolver(match_field="name", threshold=0.8)
    await r.register("entity-1", {"name": "Acme Corporation"})
    match = await r.resolve({"name": "Acme Corporation"})
    assert match is not None
    assert match.entity_id == "entity-1"
    assert match.score == 1.0
    assert match.strategy == "fuzzy"


async def test_close_match() -> None:
    r = FuzzyResolver(match_field="name", threshold=0.7)
    await r.register("entity-1", {"name": "Acme Corporation"})
    match = await r.resolve({"name": "Acme Corp"})
    assert match is not None
    assert match.entity_id == "entity-1"


async def test_no_match_below_threshold() -> None:
    r = FuzzyResolver(match_field="name", threshold=0.95)
    await r.register("entity-1", {"name": "Acme Corporation"})
    match = await r.resolve({"name": "Totally Different Co"})
    assert match is None


async def test_empty_registry_returns_none() -> None:
    r = FuzzyResolver(match_field="name")
    match = await r.resolve({"name": "Acme"})
    assert match is None


async def test_missing_field_returns_none() -> None:
    r = FuzzyResolver(match_field="name")
    await r.register("entity-1", {"name": "Acme"})
    match = await r.resolve({"id": "123"})
    assert match is None


async def test_register_missing_field_raises() -> None:
    r = FuzzyResolver(match_field="name")
    with pytest.raises(ValueError):
        await r.register("entity-1", {"id": "123"})
