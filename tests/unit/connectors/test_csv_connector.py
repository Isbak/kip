import pytest

from kip.connectors.csv import CSVConnector
from kip.domain.enums import SourceType

CSV_DATA = "name,age,city\nAlice,30,London\nBob,25,Paris\n"


def test_requires_path_or_content() -> None:
    with pytest.raises(ValueError):
        CSVConnector(source_id="s")


async def test_fetch_from_content() -> None:
    conn = CSVConnector(source_id="test", content=CSV_DATA)
    await conn.connect()
    records = [r async for r in conn.fetch()]
    assert len(records) == 2
    assert records[0].raw_data["name"] == "Alice"
    assert records[1].raw_data["name"] == "Bob"
    assert records[0].source_type == SourceType.CSV


async def test_health_check_content() -> None:
    conn = CSVConnector(source_id="test", content=CSV_DATA)
    assert await conn.health_check() is True


async def test_source_id() -> None:
    conn = CSVConnector(source_id="my-source", content=CSV_DATA)
    assert conn.source_id == "my-source"


async def test_disconnect() -> None:
    conn = CSVConnector(source_id="test", content=CSV_DATA)
    await conn.connect()
    await conn.disconnect()
