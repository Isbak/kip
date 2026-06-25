from collections.abc import AsyncIterator
from typing import Any

import structlog
from ulid import ULID

from kip.domain.enums import SourceType
from kip.domain.record import SourceRecord

logger = structlog.get_logger(__name__)


class RESTConnector:
    """
    Fetches JSON from a REST API endpoint.

    Requires kip[rest]: pip install kip[rest]
    """

    def __init__(
        self,
        source_id: str,
        base_url: str,
        headers: dict[str, str] | None = None,
        timeout: float = 30.0,
    ) -> None:
        try:
            import httpx  # noqa: F401
        except ImportError as e:
            raise ImportError(
                "RESTConnector requires kip[rest]. Install with: pip install kip[rest]"
            ) from e
        self._source_id = source_id
        self._base_url = base_url.rstrip("/")
        self._headers = headers or {}
        self._timeout = timeout
        self._client: Any = None

    @property
    def source_id(self) -> str:
        return self._source_id

    async def connect(self) -> None:
        import httpx

        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            headers=self._headers,
            timeout=self._timeout,
        )
        logger.info("rest.connect", source_id=self._source_id, base_url=self._base_url)

    async def disconnect(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None
        logger.info("rest.disconnect", source_id=self._source_id)

    def fetch(self, path: str = "", **kwargs: Any) -> AsyncIterator[SourceRecord]:
        return self._stream(path=path, **kwargs)

    async def _stream(self, path: str = "", **kwargs: Any) -> AsyncIterator[SourceRecord]:
        if self._client is None:
            raise RuntimeError("call connect() before fetch()")
        url = f"{self._base_url}/{path.lstrip('/')}" if path else self._base_url
        response = await self._client.get(url, **kwargs)
        response.raise_for_status()
        data = response.json()
        rows: list[dict[str, Any]] = [data] if isinstance(data, dict) else data
        for row in rows:
            yield SourceRecord(
                id=str(ULID()),
                source_id=self._source_id,
                raw_data=row,
                source_uri=url,
                source_type=SourceType.REST,
            )

    async def health_check(self) -> bool:
        if self._client is None:
            return False
        try:
            response = await self._client.get("/")
            status: int = response.status_code
            return status < 500
        except Exception:
            return False
