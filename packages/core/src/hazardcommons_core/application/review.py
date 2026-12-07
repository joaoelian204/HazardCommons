"""Caso de uso: revisión humana de un candidato de emparejamiento.

Solo una persona puede confirmar o rechazar un par; el algoritmo nunca lo hace. Las revisiones son de solo
agregado: cada una queda registrada con quién, cuándo y por qué, y la más reciente de cada candidato es la vigente.
"""

from __future__ import annotations

from dataclasses import dataclass

from hazardcommons_core.application.lineage import silver_path
from hazardcommons_core.application.process import ValidationFailedError
from hazardcommons_core.domain.contracts import MATCH_CANDIDATES, MATCH_REVIEWS
from hazardcommons_core.domain.relationships import MatchDecision
from hazardcommons_core.domain.values import sha256_hex
from hazardcommons_core.kernel.registry import Registry
from hazardcommons_core.ports.clock import Clock
from hazardcommons_core.ports.storage import TableStore
from hazardcommons_core.ports.validation import Validator

HUMAN_DECISIONS = frozenset({MatchDecision.CONFIRMED, MatchDecision.REJECTED})


class InvalidReviewError(ValueError):
    pass


@dataclass(frozen=True, slots=True)
class ReviewResult:
    review_id: str
    candidate_id: str
    decision: MatchDecision


class ReviewMatch:
    def __init__(self, registry: Registry) -> None:
        self._registry = registry

    def run(self, candidate_id: str, decision: MatchDecision, reviewer: str, reason: str) -> ReviewResult:
        if decision not in HUMAN_DECISIONS:
            raise InvalidReviewError("Una revisión humana solo puede ser 'confirmed' o 'rejected'.")
        if not reviewer.strip() or not reason.strip():
            raise InvalidReviewError("La revisión necesita quién la hace (reviewer) y el motivo o evidencia (reason).")

        tables = self._registry.resolve(TableStore)
        known_candidates = {
            row["candidate_id"] for part in tables.list(silver_path(MATCH_CANDIDATES)) for row in tables.read(part)
        }
        if candidate_id not in known_candidates:
            raise InvalidReviewError(f"No existe el candidato '{candidate_id}'. Ejecuta `match` y revisa los ids.")

        reviewed_at = self._registry.resolve(Clock).now()
        review_id = sha256_hex(f"{candidate_id}|{reviewer}|{reviewed_at.isoformat()}".encode())[:16]
        review_row = {
            "review_id": review_id,
            "candidate_id": candidate_id,
            "decision": str(decision),
            "reviewer": reviewer.strip(),
            "reason": reason.strip(),
            "reviewed_at": reviewed_at,
        }
        report = self._registry.resolve(Validator).validate(MATCH_REVIEWS, [review_row])
        if not report.passed:
            raise ValidationFailedError(report)
        tables.write(silver_path(MATCH_REVIEWS), [review_row], partition={"review_id": review_id})
        return ReviewResult(review_id, candidate_id, decision)
