"""Unit tests for the prompt registry and evaluation harness."""

from __future__ import annotations

import pytest

from llmops.evaluation import EvalCase, EvaluationHarness
from llmops.prompts import PromptNotFoundError, PromptRegistry


def test_registry_versions_are_incremental_and_immutable() -> None:
    """Registering the same name twice yields sequential, distinct versions."""
    registry = PromptRegistry()
    v1 = registry.register("summarize", "Summarize: {text}")
    v2 = registry.register("summarize", "TL;DR of: {text}")

    assert v1.version == 1
    assert v2.version == 2
    assert registry.latest_version("summarize") == 2
    # Original version body is preserved (immutability of history).
    assert registry.get("summarize", 1).body == "Summarize: {text}"
    assert len(registry.history("summarize")) == 2


def test_registry_render_and_missing_lookup() -> None:
    """Rendering substitutes placeholders; unknown names raise."""
    registry = PromptRegistry()
    registry.register("greet", "Hello {name}")
    assert registry.render("greet", name="Ada") == "Hello Ada"

    with pytest.raises(PromptNotFoundError):
        registry.get("does-not-exist")


def test_evaluation_harness_scores_exact_match() -> None:
    """Identical prediction/reference pairs score a perfect exact match."""
    harness = EvaluationHarness()
    report = harness.evaluate(
        [
            EvalCase(prediction="the sky is blue", reference="the sky is blue"),
            EvalCase(prediction="hello world", reference="hello world"),
        ]
    )
    scores = {m.name: m.score for m in report.metrics}
    assert scores["exact_match"] == 1.0
    assert report.sample_count == 2
