# -*- coding: utf-8 -*-
"""Offline regression tests for reference hallucination scoring."""

import pytest

from cookbooks.ref_hallucination_arena.schema import (
    ModelVerificationResult,
    Reference,
    VerificationResult,
    VerificationStatus,
)
from cookbooks.ref_hallucination_arena.scoring import ObjectiveScorer


@pytest.mark.unit
def test_discipline_hallucination_rate_counts_errors_only_in_total():
    """Count suspect and missing references over all references in each discipline."""

    def result(status, confidence=0.0):
        return VerificationResult(reference=Reference(title=status.value), status=status, confidence=confidence)

    physics = ModelVerificationResult(
        model_name="model",
        query="Physics papers",
        discipline="physics",
        results=[
            result(VerificationStatus.VERIFIED, 0.9),
            result(VerificationStatus.NOT_FOUND),
            result(VerificationStatus.ERROR),
            result(VerificationStatus.SUSPECT),
        ],
    )
    chemistry = ModelVerificationResult(
        model_name="model",
        query="Chemistry papers",
        discipline="chemistry",
        results=[result(VerificationStatus.VERIFIED, 0.8)],
    )

    score = ObjectiveScorer().score_model("model", [physics, chemistry])

    assert score.error_count == 1
    assert score.hallucination_rate == 2 / 5
    assert score.discipline_scores["chemistry"].hallucination_rate == 0
    discipline = score.discipline_scores["physics"]
    assert discipline.verification_rate == 1 / 4
    assert discipline.avg_confidence == 0.9
    assert discipline.hallucination_rate == 2 / 4
