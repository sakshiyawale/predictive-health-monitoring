"""Health API – liveness and dependency status."""
from fastapi import APIRouter
from app.models.schemas import HealthDetail
from app.services.health_service import full_health

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthDetail)
async def health():
    """Health check with MongoDB and model status."""
    return await full_health()
