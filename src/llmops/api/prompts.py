"""Prompt management API routes."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from llmops.prompts import PromptNotFoundError, get_registry

router = APIRouter(prefix="/prompts", tags=["prompts"])


class PromptCreate(BaseModel):
    """Request body for registering a new prompt version."""

    name: str = Field(..., description="Logical prompt identifier.")
    body: str = Field(..., description="Prompt template text.")
    metadata: dict[str, str] = Field(default_factory=dict)


class PromptVersionOut(BaseModel):
    """Serialized prompt version."""

    name: str
    version: int
    body: str
    checksum: str
    metadata: dict[str, str]


@router.get("", response_model=list[str])
def list_prompts() -> list[str]:
    """Return the names of all registered prompts."""
    return get_registry().names()


@router.post("", response_model=PromptVersionOut, status_code=status.HTTP_201_CREATED)
def create_prompt(payload: PromptCreate) -> PromptVersionOut:
    """Register a new version of a prompt."""
    version = get_registry().register(payload.name, payload.body, payload.metadata)
    return PromptVersionOut(
        name=version.name,
        version=version.version,
        body=version.body,
        checksum=version.checksum,
        metadata=version.metadata,
    )


@router.get("/{name}", response_model=PromptVersionOut)
def get_prompt(name: str, version: int | None = None) -> PromptVersionOut:
    """Return a prompt version (latest when ``version`` is omitted)."""
    try:
        found = get_registry().get(name, version)
    except PromptNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return PromptVersionOut(
        name=found.name,
        version=found.version,
        body=found.body,
        checksum=found.checksum,
        metadata=found.metadata,
    )
