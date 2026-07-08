"""Evaluation harness for scoring LLM outputs against metrics.

The harness runs a set of :class:`Metric` scorers over ``(prediction,
reference)`` pairs and aggregates the results. Metrics are intentionally simple
and deterministic so the scaffold has no external dependencies; richer metrics
(model-graded, semantic-similarity, toxicity) would plug in via the same
:class:`Metric` protocol.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class EvalCase:
    """A single evaluation example."""

    prediction: str
    reference: str


@dataclass(frozen=True)
class MetricResult:
    """The aggregate score for one metric across a dataset."""

    name: str
    score: float
    sample_count: int


@runtime_checkable
class Metric(Protocol):
    """A scorer that returns a value in ``[0.0, 1.0]`` for a single case."""

    name: str

    def score(self, case: EvalCase) -> float:
        """Score a single :class:`EvalCase`."""
        ...


class ExactMatch:
    """Fraction of predictions that exactly equal the reference (trimmed)."""

    name = "exact_match"

    def score(self, case: EvalCase) -> float:
        """Return ``1.0`` on an exact (whitespace-trimmed) match else ``0.0``."""
        return 1.0 if case.prediction.strip() == case.reference.strip() else 0.0


class TokenOverlap:
    """Jaccard token overlap between prediction and reference."""

    name = "token_overlap"

    def score(self, case: EvalCase) -> float:
        """Return the Jaccard similarity of the two token sets."""
        pred = set(case.prediction.lower().split())
        ref = set(case.reference.lower().split())
        if not pred and not ref:
            return 1.0
        union = pred | ref
        if not union:
            return 0.0
        return len(pred & ref) / len(union)


@dataclass
class EvaluationReport:
    """The result of running an evaluation over a dataset."""

    metrics: list[MetricResult]
    sample_count: int

    def overall(self) -> float:
        """Return the unweighted mean across all metric scores."""
        if not self.metrics:
            return 0.0
        return sum(m.score for m in self.metrics) / len(self.metrics)


class EvaluationHarness:
    """Runs a collection of metrics over an evaluation dataset."""

    def __init__(self, metrics: Sequence[Metric] | None = None) -> None:
        self.metrics: list[Metric] = list(metrics) if metrics else [ExactMatch(), TokenOverlap()]

    def evaluate(self, cases: Sequence[EvalCase]) -> EvaluationReport:
        """Score ``cases`` with each configured metric and aggregate.

        Args:
            cases: The evaluation dataset.

        Returns:
            An :class:`EvaluationReport` with one entry per metric.
        """
        results: list[MetricResult] = []
        for metric in self.metrics:
            if cases:
                mean = sum(metric.score(case) for case in cases) / len(cases)
            else:
                mean = 0.0
            results.append(
                MetricResult(name=metric.name, score=mean, sample_count=len(cases))
            )
        return EvaluationReport(metrics=results, sample_count=len(cases))
