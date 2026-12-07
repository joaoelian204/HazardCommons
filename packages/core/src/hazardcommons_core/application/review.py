"""Casos de uso de revisión humana: confirmar o rechazar un candidato de emparejamiento o una cifra extraída.

Solo una persona confirma; los algoritmos nunca lo hacen. Las revisiones son de solo agregado: cada una registra quién,
cuándo y por qué, y la más reciente de cada elemento es la vigente.
"""

from __future__ import annotations

from dataclasses import dataclass

from hazardcommons_core.application.lineage import silver_path
from hazardcommons_core.application.process import ValidationFailedError
from hazardcommons_core.domain.contracts import FIGURE_REVIEWS, MATCH_CANDIDATES, MATCH_REVIEWS, REPORTED_FIGURES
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
    subject_id: str
    decision: MatchDecision

    @property
    def candidate_id(self) -> str:
        return self.subject_id


@dataclass(frozen=True, slots=True)
class _ReviewTarget:
    subjects_dataset: str
    subject_field: str
    reviews_dataset: str
    subject_name: str


class _HumanReview:
    target: _ReviewTarget

    def __init__(self, registry: Registry) -> None:
        self._registry = registry

    def run(self, subject_id: str, decision: MatchDecision, reviewer: str, reason: str) -> ReviewResult:
        if decision not in HUMAN_DECISIONS:
            raise InvalidReviewError("Una revisión humana solo puede ser 'confirmed' o 'rejected'.")
        if not reviewer.strip() or not reason.strip():
            raise InvalidReviewError("La revisión necesita quién la hace (reviewer) y el motivo o evidencia (reason).")

        tables = self._registry.resolve(TableStore)
        field_name = self.target.subject_field
        known_subjects = {
            row[field_name]
            for part in tables.list(silver_path(self.target.subjects_dataset))
            for row in tables.read(part)
        }
        if subject_id not in known_subjects:
            raise InvalidReviewError(f"No existe {self.target.subject_name} '{subject_id}'.")

        reviewed_at = self._registry.resolve(Clock).now()
        review_id = sha256_hex(f"{subject_id}|{reviewer}|{reviewed_at.isoformat()}".encode())[:16]
        review_row = {
            "review_id": review_id,
            field_name: subject_id,
            "decision": str(decision),
            "reviewer": reviewer.strip(),
            "reason": reason.strip(),
            "reviewed_at": reviewed_at,
        }
        report = self._registry.resolve(Validator).validate(self.target.reviews_dataset, [review_row])
        if not report.passed:
            raise ValidationFailedError(report)
        tables.write(silver_path(self.target.reviews_dataset), [review_row], partition={"review_id": review_id})
        return ReviewResult(review_id, subject_id, decision)


class ReviewMatch(_HumanReview):
    target = _ReviewTarget(MATCH_CANDIDATES, "candidate_id", MATCH_REVIEWS, "el candidato")


class ReviewFigure(_HumanReview):
    target = _ReviewTarget(REPORTED_FIGURES, "figure_id", FIGURE_REVIEWS, "la cifra")
