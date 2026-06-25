import pytest

from kip.resolution.deterministic import DeterministicResolver


async def test_register_and_resolve() -> None:
    r = DeterministicResolver(key_fields=["id"])
    await r.register("entity-1", {"id": "abc123"})
    match = await r.resolve({"id": "abc123"})
    assert match is not None
    assert match.entity_id == "entity-1"
    assert match.score == 1.0
    assert match.strategy == "deterministic"


async def test_no_match_returns_none() -> None:
    r = DeterministicResolver(key_fields=["id"])
    match = await r.resolve({"id": "unknown"})
    assert match is None


async def test_missing_key_returns_none() -> None:
    r = DeterministicResolver(key_fields=["id"])
    await r.register("entity-1", {"id": "abc"})
    match = await r.resolve({"name": "Alice"})
    assert match is None


async def test_composite_key() -> None:
    r = DeterministicResolver(key_fields=["source", "ext_id"])
    await r.register("entity-1", {"source": "erp", "ext_id": "P001"})
    assert await r.resolve({"source": "erp", "ext_id": "P001"}) is not None
    assert await r.resolve({"source": "crm", "ext_id": "P001"}) is None


def test_empty_key_fields_rejected() -> None:
    with pytest.raises(ValueError):
        DeterministicResolver(key_fields=[])


async def test_register_missing_key_raises() -> None:
    r = DeterministicResolver(key_fields=["id"])
    with pytest.raises(ValueError):
        await r.register("entity-1", {"name": "Alice"})
