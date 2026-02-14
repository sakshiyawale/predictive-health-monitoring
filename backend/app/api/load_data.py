"""Load dataset into MongoDB (triggered via API or startup)."""
from fastapi import APIRouter
from pydantic import BaseModel
from app.services.dataset import load_clinical_into_mongo

router = APIRouter(prefix="/api/v1", tags=["data"])


class LoadResponse(BaseModel):
    loaded: int
    message: str


@router.post("/load-data", response_model=LoadResponse)
async def load_data(limit: int | None = 2000):
    """Load clinical_data.csv into MongoDB. Run download_data.py first."""
    n = await load_clinical_into_mongo(limit=limit)
    return LoadResponse(loaded=n, message=f"Loaded {n} patients into MongoDB.")
