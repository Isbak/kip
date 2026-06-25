from collections.abc import AsyncIterator
from typing import Any

import structlog
from ulid import ULID

from kip.domain.enums import SourceType
from kip.domain.record import SourceRecord

logger = structlog.get_logger(__name__)


class SQLConnector:
    """
    Queries a SQL database via async SQLAlchemy.

    Requires kip[sql]: pip install kip[sql]
    """

    def __init__(
        self,
        source_id: str,
        dsn: str,
    ) -> None:
        try:
            import sqlalchemy  # noqa: F401
        except ImportError as e:
            raise ImportError(
                "SQLConnector requires kip[sql]. Install with: pip install kip[sql]"
            ) from e
        self._source_id = source_id
        self._dsn = dsn
        self._engine: Any = None

    @property
    def source_id(self) -> str:
        return self._source_id

    async def connect(self) -> None:
        from sqlalchemy.ext.asyncio import create_async_engine

        self._engine = create_async_engine(self._dsn)
        logger.info("sql.connect", source_id=self._source_id)

    async def disconnect(self) -> None:
        if self._engine is not None:
            await self._engine.dispose()
            self._engine = None
        logger.info("sql.disconnect", source_id=self._source_id)

    def fetch(self, query: str = "", **kwargs: Any) -> AsyncIterator[SourceRecord]:
        return self._stream(query=query, **kwargs)

    async def _stream(self, query: str = "", **_kwargs: Any) -> AsyncIterator[SourceRecord]:
        if self._engine is None:
            raise RuntimeError("call connect() before fetch()")
        from sqlalchemy import text

        async with self._engine.connect() as conn:
            result = await conn.execute(text(query))
            columns = list(result.keys())
            for row in result.fetchall():
                yield SourceRecord(
                    id=str(ULID()),
                    source_id=self._source_id,
                    raw_data=dict(zip(columns, row, strict=True)),
                    source_uri=f"{self._dsn}?query={query[:80]}",
                    source_type=SourceType.SQL,
                )

    async def health_check(self) -> bool:
        if self._engine is None:
            return False
        try:
            from sqlalchemy import text

            async with self._engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            return True
        except Exception:
            return False
