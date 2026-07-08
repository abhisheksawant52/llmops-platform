"""Deployment API routes."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from llmops.deployment import DeploymentError, get_manager

router = APIRouter(prefix="/deployments", tags=["deployments"])


class DeploymentRequest(BaseModel):
    """Request body for promoting a prompt/model pair to an environment."""

    environment: str = Field(..., description="Target environment, e.g. 'prod'.")
    prompt_name: str
    prompt_version: int = Field(..., ge=1)
    model: str


class DeploymentOut(BaseModel):
    """Serialized deployment state."""

    environment: str
    prompt_name: str
    prompt_version: int
    model: str
    status: str


def _serialize(deployment) -> DeploymentOut:  # noqa: ANN001 - internal helper
    """Serialize a :class:`llmops.deployment.Deployment`."""
    return DeploymentOut(
        environment=deployment.environment,
        prompt_name=deployment.prompt_name,
        prompt_version=deployment.prompt_version,
        model=deployment.model,
        status=deployment.status.value,
    )


@router.post("", response_model=DeploymentOut, status_code=status.HTTP_201_CREATED)
def create_deployment(payload: DeploymentRequest) -> DeploymentOut:
    """Promote a prompt/model pair as the active deployment for an environment."""
    deployment = get_manager().deploy(
        payload.environment,
        payload.prompt_name,
        payload.prompt_version,
        payload.model,
    )
    return _serialize(deployment)


@router.get("/{environment}", response_model=DeploymentOut)
def get_deployment(environment: str) -> DeploymentOut:
    """Return the active deployment for ``environment``."""
    try:
        return _serialize(get_manager().active(environment))
    except DeploymentError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


@router.post("/{environment}/rollback", response_model=DeploymentOut)
def rollback_deployment(environment: str) -> DeploymentOut:
    """Roll ``environment`` back to its previous deployment."""
    try:
        return _serialize(get_manager().rollback(environment))
    except DeploymentError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
