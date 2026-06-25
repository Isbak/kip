from typing import Any

import structlog

from kip.domain.record import SourceRecord
from kip.extraction.base import ExtractionResult

logger = structlog.get_logger(__name__)


class LLMExtractor:
    """
    Uses Claude to extract structured fields from unstructured source records.

    Requires kip[llm]: pip install kip[llm]
    """

    DEFAULT_MODEL = "claude-sonnet-4-6"

    def __init__(
        self,
        schema: dict[str, str],
        model: str = DEFAULT_MODEL,
        system_prompt: str | None = None,
    ) -> None:
        try:
            import anthropic  # noqa: F401
        except ImportError as e:
            raise ImportError(
                "LLMExtractor requires kip[llm]. Install with: pip install kip[llm]"
            ) from e
        self._schema = schema
        self._model = model
        self._system_prompt = system_prompt or self._default_system_prompt()
        self._client: Any = None

    def _default_system_prompt(self) -> str:
        fields = ", ".join(f"{k} ({v})" for k, v in self._schema.items())
        return (
            "Extract the following fields from the provided text and return a JSON object: "
            f"{fields}. Return only valid JSON with exactly these keys. "
            "Use null for missing values."
        )

    async def extract(self, record: SourceRecord) -> ExtractionResult:
        import json

        import anthropic

        if self._client is None:
            self._client = anthropic.AsyncAnthropic()

        content = str(record.raw_data)
        message = await self._client.messages.create(
            model=self._model,
            max_tokens=1024,
            system=self._system_prompt,
            messages=[{"role": "user", "content": content}],
        )
        text = message.content[0].text.strip()
        try:
            fields: dict[str, Any] = json.loads(text)
        except json.JSONDecodeError:
            logger.warning("llm.extract.parse_error", record_id=record.id, response=text[:200])
            fields = {}

        return ExtractionResult(
            record_id=record.id,
            fields=fields,
            confidence_score=0.8,
            warnings=[] if fields else ["LLM response could not be parsed as JSON"],
        )
