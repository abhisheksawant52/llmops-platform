"""Monitoring collector for latency, cost, and quality metrics.

Records per-inference observations and computes rolling aggregates that a
dashboard or alerting rule would consume. Cost is derived from token counts and
a configurable per-1K-token price.
"""

from __future__ import annotations

from dataclasses import dataclass
from statistics import mean


@dataclass(frozen=True)
class InferenceObservation:
    """A single recorded inference event."""

    model: str
    latency_ms: float
    prompt_tokens: int
    completion_tokens: int
    quality_score: float | None = None


@dataclass
class MetricsSnapshot:
    """Aggregated metrics over the collected observations."""

    count: int
    avg_latency_ms: float
    p95_latency_ms: float
    total_tokens: int
    total_cost_usd: float
    avg_quality: float | None


class MetricsCollector:
    """Collects inference observations and produces aggregate snapshots."""

    def __init__(self, cost_per_1k_tokens_usd: float = 0.002) -> None:
        self.cost_per_1k_tokens_usd = cost_per_1k_tokens_usd
        self._observations: list[InferenceObservation] = []

    def record(
        self,
        model: str,
        latency_ms: float,
        prompt_tokens: int,
        completion_tokens: int,
        quality_score: float | None = None,
    ) -> InferenceObservation:
        """Record a single inference observation and return it."""
        observation = InferenceObservation(
            model=model,
            latency_ms=latency_ms,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            quality_score=quality_score,
        )
        self._observations.append(observation)
        return observation

    def _percentile(self, values: list[float], pct: float) -> float:
        """Return the ``pct`` percentile using nearest-rank on sorted values."""
        if not values:
            return 0.0
        ordered = sorted(values)
        rank = max(0, min(len(ordered) - 1, round(pct / 100 * (len(ordered) - 1))))
        return ordered[rank]

    def snapshot(self) -> MetricsSnapshot:
        """Compute an aggregate :class:`MetricsSnapshot` of all observations."""
        obs = self._observations
        if not obs:
            return MetricsSnapshot(0, 0.0, 0.0, 0, 0.0, None)

        latencies = [o.latency_ms for o in obs]
        total_tokens = sum(o.prompt_tokens + o.completion_tokens for o in obs)
        qualities = [o.quality_score for o in obs if o.quality_score is not None]

        return MetricsSnapshot(
            count=len(obs),
            avg_latency_ms=mean(latencies),
            p95_latency_ms=self._percentile(latencies, 95),
            total_tokens=total_tokens,
            total_cost_usd=round(total_tokens / 1000 * self.cost_per_1k_tokens_usd, 6),
            avg_quality=mean(qualities) if qualities else None,
        )

    def reset(self) -> None:
        """Clear all recorded observations."""
        self._observations.clear()


_default_collector = MetricsCollector()


def get_collector() -> MetricsCollector:
    """Return the process-wide default metrics collector."""
    return _default_collector
