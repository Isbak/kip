import pytest
from ulid import ULID

from kip.domain.enums import SourceType
from kip.domain.record import SourceRecord
from kip.domain.source import SourceConfig
from kip.stores.memory import InMemoryKIPStore


@pytest.fixture
def store() -> InMemoryKIPStore:
    return InMemoryKIPStore()


@pytest.fixture
def sample_source_config() -> SourceConfig:
    return SourceConfig(
        id=str(ULID()),
        name="test-source",
        source_type=SourceType.CSV,
    )


@pytest.fixture
def sample_record() -> SourceRecord:
    return SourceRecord(
        id=str(ULID()),
        source_id="test-source",
        raw_data={"name": "Acme Corp", "revenue": "1500000 USD", "founded": "2000-01-15"},
        source_uri="test://source",
        source_type=SourceType.CSV,
    )
