"""
HGKP integration — push KIP EvidencePackages into the HGKP approval workflow.

Requires kip[hgkp]: pip install kip[hgkp]
"""

from typing import Any

import structlog

from kip.domain.evidence import EvidencePackage

logger = structlog.get_logger(__name__)


class HGKPIntegration:
    """
    Submits EvidencePackages to HGKP as CANDIDATE_LLM knowledge assertions.

    engine: an hgkp.ApprovalEngine instance (injected to avoid hard coupling).
    """

    def __init__(self, engine: Any) -> None:
        try:
            import hgkp  # noqa: F401
        except ImportError as e:
            raise ImportError(
                "HGKPIntegration requires kip[hgkp]. Install with: pip install kip[hgkp]"
            ) from e
        self._engine = engine

    async def submit(self, pkg: EvidencePackage) -> Any:
        """Submit a single EvidencePackage to HGKP as a candidate assertion."""
        from hgkp import EvidenceType, KnowledgeState, KnowledgeStore, Provenance

        provenance = Provenance(
            source_uri=pkg.source_uri,
            source_type=EvidenceType(pkg.provenance.get("source_type", EvidenceType.SYSTEM.value)),
            creator_id=pkg.provenance.get("creator_id", "kip"),
            confidence_score=pkg.confidence_score,
            extraction_method=pkg.extraction_method,
        )
        assertion = await self._engine.submit_candidate(
            subject=pkg.subject,
            predicate=pkg.predicate,
            object_value=pkg.object_value,
            object_type=pkg.object_type,
            domain=pkg.domain,
            ontology_class=pkg.ontology_class,
            knowledge_store=KnowledgeStore.INTERNAL,
            provenance=provenance,
            candidate_state=KnowledgeState.CANDIDATE_LLM,
        )
        logger.info(
            "hgkp.submitted",
            evidence_id=pkg.id,
            assertion_id=assertion.id,
            subject=pkg.subject,
        )
        return assertion

    async def submit_all(self, packages: list[EvidencePackage]) -> list[Any]:
        """Submit a batch of EvidencePackages to HGKP."""
        return [await self.submit(pkg) for pkg in packages]
