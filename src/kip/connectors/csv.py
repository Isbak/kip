import csv
import io
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

import structlog
from ulid import ULID

from kip.domain.enums import SourceType
from kip.domain.record import SourceRecord

logger = structlog.get_logger(__name__)


class CSVConnector:
    """Reads CSV files from the local filesystem or a string buffer."""

    def __init__(
        self,
        source_id: str,
        path: str | Path | None = None,
        content: str | None = None,
        delimiter: str = ",",
        encoding: str = "utf-8",
    ) -> None:
        if path is None and content is None:
            raise ValueError("provide either path or content")
        self._source_id = source_id
        self._path = Path(path) if path is not None else None
        self._content = content
        self._delimiter = delimiter
        self._encoding = encoding

    @property
    def source_id(self) -> str:
        return self._source_id

    async def connect(self) -> None:
        logger.info("csv.connect", source_id=self._source_id)

    async def disconnect(self) -> None:
        logger.info("csv.disconnect", source_id=self._source_id)

    def fetch(self, **kwargs: Any) -> AsyncIterator[SourceRecord]:
        return self._stream(**kwargs)

    async def _stream(self, **_kwargs: Any) -> AsyncIterator[SourceRecord]:
        source_uri = str(self._path) if self._path is not None else f"memory://{self._source_id}"
        if self._path is not None:
            text = self._path.read_text(encoding=self._encoding)
        else:
            text = self._content or ""

        reader = csv.DictReader(io.StringIO(text), delimiter=self._delimiter)
        for row in reader:
            yield SourceRecord(
                id=str(ULID()),
                source_id=self._source_id,
                raw_data=dict(row),
                source_uri=source_uri,
                source_type=SourceType.CSV,
            )

    async def health_check(self) -> bool:
        if self._path is not None:
            return self._path.exists()
        return True
