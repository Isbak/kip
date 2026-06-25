import json

import pytest

from kip.connectors.json import JSONConnector
from kip.domain.enums import SourceType

LIST_DATA = json.dumps([{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}])
DICT_DATA = json.dumps({"id": 1, "name": "Alice"})


def test_requires_path_or_content() -> None:
    with pytest.raises(ValueError):
        JSONConnector(source_id="s")


async def test_fetch_list() -> None:
    conn = JSONConnector(source_id="test", content=LIST_DATA)
    await conn.connect()
    records = [r async for r in conn.fetch()]
    assert len(records) == 2
    assert records[0].raw_data["name"] == "Alice"
    assert records[0].source_type == SourceType.JSON


async def test_fetch_single_dict() -> None:
    conn = JSONConnector(source_id="test", content=DICT_DATA)
    records = [r async for r in conn.fetch()]
    assert len(records) == 1
    assert records[0].raw_data["name"] == "Alice"


async def test_source_id() -> None:
    conn = JSONConnector(source_id="json-src", content=LIST_DATA)
    assert conn.source_id == "json-src"
