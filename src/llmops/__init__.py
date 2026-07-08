"""llmops-platform: prompt management, evaluation, deployment, and monitoring.

This package provides a FastAPI application and supporting domain services for
operating large language model workloads across their lifecycle:

* :mod:`llmops.prompts` - a versioned prompt registry.
* :mod:`llmops.evaluation` - an evaluation harness that scores LLM outputs.
* :mod:`llmops.deployment` - a deployment manager for prompts and models.
* :mod:`llmops.monitoring` - a collector for latency, cost, and quality metrics.
"""

from __future__ import annotations

__all__ = ["__version__"]

__version__ = "0.1.0"
