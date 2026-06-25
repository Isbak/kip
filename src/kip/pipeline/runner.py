from dataclasses import dataclass, field

import structlog
from ulid import ULID

from kip.domain.enums import utcnow
from kip.domain.evidence import EvidencePackage
from kip.pipeline.builder import PipelineConfig
from kip.stores.base import AbstractKIPStore

logger = structlog.get_logger(__name__)


@dataclass
class PipelineResult:
    pipeline_name: str
    records_fetched: int = 0
    records_normalized: int = 0
    evidence_packages: list[EvidencePackage] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def success(self) -> bool:
        return not self.errors


class PipelineRunner:
    """
    Orchestrates the full KIP ingestion chain for a PipelineConfig.

    Connect → Fetch → Extract → Normalize → Resolve → Map → Package → Store
    """

    def __init__(self, store: AbstractKIPStore) -> None:
        self._store = store

    async def run(self, config: PipelineConfig) -> PipelineResult:
        result = PipelineResult(pipeline_name=config.name)
        log = logger.bind(pipeline=config.name)

        try:
            await config.connector.connect()
            log.info("pipeline.start")

            async for raw_record in config.connector.fetch():
                result.records_fetched += 1
                await self._store.save_record(raw_record)

                extraction = await config.extractor.extract(raw_record)
                result.warnings.extend(extraction.warnings)

                normalized_fields = dict(extraction.fields)
                for field_name, normalizer in config.normalizers.items():
                    if field_name in normalized_fields:
                        normalized_fields[field_name] = await normalizer.normalize(
                            normalized_fields[field_name]
                        )

                from kip.extraction.base import ExtractionResult

                normalized_result = ExtractionResult(
                    record_id=extraction.record_id,
                    fields=normalized_fields,
                    warnings=extraction.warnings,
                    confidence_score=extraction.confidence_score,
                )

                entity_id: str | None = None
                if config.resolver is not None:
                    match = await config.resolver.resolve(normalized_fields)
                    if match is not None:
                        entity_id = match.entity_id
                    else:
                        entity_id = str(ULID())
                        await config.resolver.register(entity_id, normalized_fields)

                canonical = await config.mapper.map(
                    normalized_result,
                    source_record_id=raw_record.id,
                    entity_id=entity_id,
                )
                await self._store.save_canonical(canonical)
                result.records_normalized += 1

                pkg = EvidencePackage(
                    id=str(ULID()),
                    canonical_record_id=canonical.id,
                    subject=canonical.subject,
                    predicate=canonical.predicate,
                    object_value=canonical.object_value,
                    object_type=canonical.object_type,
                    domain=canonical.domain,
                    ontology_class=canonical.ontology_class,
                    source_uri=raw_record.source_uri,
                    extraction_method=f"kip:{raw_record.source_type.value}",
                    confidence_score=canonical.confidence_score,
                    provenance={
                        "source_uri": raw_record.source_uri,
                        "source_type": raw_record.source_type.value,
                        "extraction_method": f"kip:{raw_record.source_type.value}",
                        "creator_id": "kip",
                        "confidence_score": canonical.confidence_score,
                        "extracted_at": raw_record.extracted_at.isoformat(),
                        "pipeline": config.name,
                    },
                    created_at=utcnow(),
                )
                await self._store.save_evidence(pkg)
                result.evidence_packages.append(pkg)

        except Exception as exc:
            log.error("pipeline.error", error=str(exc))
            result.errors.append(str(exc))
        finally:
            await config.connector.disconnect()

        log.info(
            "pipeline.complete",
            fetched=result.records_fetched,
            normalized=result.records_normalized,
            packages=len(result.evidence_packages),
            errors=len(result.errors),
        )
        return result
