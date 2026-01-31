"""Health check endpoints."""

from fastapi import APIRouter, status
from pydantic import BaseModel
from datetime import datetime
import sys

router = APIRouter()


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    timestamp: datetime
    version: str
    python_version: str
    environment: str


class ReadinessResponse(BaseModel):
    """Readiness check response model."""
    ready: bool
    services: dict


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint.
    Returns basic service health information.
    """
    from src.config import settings
    
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow(),
        version="0.1.0",
        python_version=sys.version.split()[0],
        environment=settings.environment
    )


@router.get("/readiness", response_model=ReadinessResponse)
async def readiness_check():
    """
    Readiness check endpoint.
    Verifies all dependencies are ready.
    """
    # TODO: Add actual checks for:
    # - Redis connection
    # - Vector store availability
    # - Model loading status
    
    services = {
        "redis": "connected",
        "vector_store": "ready",
        "agents": "initialized"
    }
    
    return ReadinessResponse(
        ready=True,
        services=services
    )


@router.get("/liveness")
async def liveness_check():
    """
    Liveness check endpoint.
    Simple check that the service is running.
    """
    return {"alive": True}
