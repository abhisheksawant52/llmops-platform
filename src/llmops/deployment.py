"""Deployment manager for prompt and model versions.

Tracks which prompt version and model are serving traffic in each environment,
supporting promotion and rollback. The manager is deliberately storage-agnostic;
in production it would persist state to a database or config store.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class DeploymentStatus(str, Enum):
    """Lifecycle state of a deployment."""

    PENDING = "pending"
    ACTIVE = "active"
    ROLLED_BACK = "rolled_back"


class DeploymentError(RuntimeError):
    """Raised when a deployment operation is invalid."""


@dataclass
class Deployment:
    """A single deployment of a prompt/model pair to an environment."""

    environment: str
    prompt_name: str
    prompt_version: int
    model: str
    status: DeploymentStatus = DeploymentStatus.PENDING
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class DeploymentManager:
    """Manages active deployments per environment with rollback history."""

    def __init__(self) -> None:
        self._active: dict[str, Deployment] = {}
        self._history: dict[str, list[Deployment]] = {}

    def deploy(
        self,
        environment: str,
        prompt_name: str,
        prompt_version: int,
        model: str,
    ) -> Deployment:
        """Promote a prompt/model pair to ``environment`` as the active release.

        The previously active deployment (if any) is retained in history so it
        can be restored via :meth:`rollback`.
        """
        deployment = Deployment(
            environment=environment,
            prompt_name=prompt_name,
            prompt_version=prompt_version,
            model=model,
            status=DeploymentStatus.ACTIVE,
        )
        history = self._history.setdefault(environment, [])
        if environment in self._active:
            history.append(self._active[environment])
        self._active[environment] = deployment
        return deployment

    def active(self, environment: str) -> Deployment:
        """Return the currently active deployment for ``environment``."""
        try:
            return self._active[environment]
        except KeyError as exc:
            raise DeploymentError(f"no active deployment for {environment!r}") from exc

    def rollback(self, environment: str) -> Deployment:
        """Restore the previous deployment for ``environment``.

        Raises:
            DeploymentError: If there is no prior deployment to roll back to.
        """
        history = self._history.get(environment, [])
        if not history:
            raise DeploymentError(f"nothing to roll back for {environment!r}")
        current = self._active.get(environment)
        if current is not None:
            current.status = DeploymentStatus.ROLLED_BACK
        previous = history.pop()
        previous.status = DeploymentStatus.ACTIVE
        self._active[environment] = previous
        return previous

    def environments(self) -> list[str]:
        """Return the sorted list of environments with an active deployment."""
        return sorted(self._active)


_default_manager = DeploymentManager()


def get_manager() -> DeploymentManager:
    """Return the process-wide default deployment manager."""
    return _default_manager
