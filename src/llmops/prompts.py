"""Prompt registry with immutable versioning.

The registry stores named prompts, each with an ordered list of immutable
versions. Registering a new body for an existing name creates a new version;
existing versions are never mutated. This mirrors how production prompt stores
track lineage so that deployments can pin an exact version.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timezone


class PromptNotFoundError(KeyError):
    """Raised when a requested prompt or version does not exist."""


@dataclass(frozen=True)
class PromptVersion:
    """An immutable version of a prompt template."""

    name: str
    version: int
    body: str
    created_at: datetime
    checksum: str
    metadata: dict[str, str] = field(default_factory=dict)


def _checksum(body: str) -> str:
    """Return a stable SHA-256 checksum for a prompt body."""
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


class PromptRegistry:
    """In-memory registry of versioned prompt templates.

    A production deployment would back this with the configured object store
    (see :data:`llmops.config.Settings.prompt_store_bucket`); the in-memory
    implementation keeps the API identical for tests and local development.
    """

    def __init__(self) -> None:
        self._prompts: dict[str, list[PromptVersion]] = {}

    def register(
        self,
        name: str,
        body: str,
        metadata: dict[str, str] | None = None,
    ) -> PromptVersion:
        """Register a new version of ``name`` and return it.

        Args:
            name: Logical prompt identifier.
            body: The prompt template text.
            metadata: Optional free-form metadata stored with the version.

        Returns:
            The newly created :class:`PromptVersion`.
        """
        versions = self._prompts.setdefault(name, [])
        version = PromptVersion(
            name=name,
            version=len(versions) + 1,
            body=body,
            created_at=datetime.now(timezone.utc),
            checksum=_checksum(body),
            metadata=dict(metadata or {}),
        )
        versions.append(version)
        return version

    def get(self, name: str, version: int | None = None) -> PromptVersion:
        """Return a specific version, or the latest when ``version`` is ``None``.

        Raises:
            PromptNotFoundError: If the prompt or version does not exist.
        """
        try:
            versions = self._prompts[name]
        except KeyError as exc:
            raise PromptNotFoundError(f"unknown prompt: {name!r}") from exc

        if version is None:
            return versions[-1]

        for candidate in versions:
            if candidate.version == version:
                return candidate
        raise PromptNotFoundError(f"prompt {name!r} has no version {version}")

    def latest_version(self, name: str) -> int:
        """Return the highest version number registered for ``name``."""
        return self.get(name).version

    def history(self, name: str) -> list[PromptVersion]:
        """Return all versions of ``name`` in registration order."""
        if name not in self._prompts:
            raise PromptNotFoundError(f"unknown prompt: {name!r}")
        return list(self._prompts[name])

    def names(self) -> list[str]:
        """Return the sorted list of registered prompt names."""
        return sorted(self._prompts)

    def render(self, name: str, version: int | None = None, **values: str) -> str:
        """Render a prompt version by substituting ``{placeholder}`` values."""
        template = self.get(name, version).body
        return template.format(**values)


_default_registry = PromptRegistry()


def get_registry() -> PromptRegistry:
    """Return the process-wide default prompt registry."""
    return _default_registry
