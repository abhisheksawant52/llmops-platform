"""Evaluation API routes."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel, Field

from llmops.evaluation import EvalCase, EvaluationHarness

router = APIRouter(prefix="/evaluations", tags=["evaluations"])


class EvalCaseIn(BaseModel):
    """A single prediction/reference pair to score."""

    prediction: str
    reference: str


class EvaluationRequest(BaseModel):
    """Request body for running an evaluation."""

    cases: list[EvalCaseIn] = Field(..., min_length=1)


class MetricResultOut(BaseModel):
    """Serialized metric result."""

    name: str
    score: float
    sample_count: int


class EvaluationResponse(BaseModel):
    """Aggregated evaluation response."""

    metrics: list[MetricResultOut]
    sample_count: int
    overall: float


@router.post("/run", response_model=EvaluationResponse)
def run_evaluation(payload: EvaluationRequest) -> EvaluationResponse:
    """Run the default evaluation harness over the supplied cases."""
    harness = EvaluationHarness()
    report = harness.evaluate(
        [EvalCase(prediction=c.prediction, reference=c.reference) for c in payload.cases]
    )
    return EvaluationResponse(
        metrics=[
            MetricResultOut(name=m.name, score=m.score, sample_count=m.sample_count)
            for m in report.metrics
        ],
        sample_count=report.sample_count,
        overall=report.overall(),
    )
