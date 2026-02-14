"""Vitals API – store and retrieve time-series vitals per patient."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.models.schemas import VitalReadingsOut
from app.services.vitals_service import add_vital, get_vitals_for_patient

router = APIRouter(prefix="/api/v1", tags=["vitals"])


class VitalReadingIn(BaseModel):
    name: str = "heart_rate"
    value: float
    dt: float | None = None


@router.post("/patients/{patient_id}/vitals")
async def post_vital(patient_id: str, body: VitalReadingIn):
    """Append one vital reading for a patient (e.g. from a monitor or manual entry)."""
    ok = await add_vital(patient_id, body.name, body.value, body.dt)
    if not ok:
        raise HTTPException(status_code=404, detail="Patient not found or invalid")
    return {"ok": True, "metric": body.name, "value": body.value}


@router.get("/patients/{patient_id}/vitals", response_model=VitalReadingsOut)
async def get_patient_vitals(
    patient_id: str,
    metric_name: str = "heart_rate",
    limit: int = 100,
):
    """Get time-series vitals for a patient (for charts and prediction input)."""
    values = await get_vitals_for_patient(patient_id, name=metric_name, limit=limit)
    return VitalReadingsOut(
        patient_id=patient_id,
        metric_name=metric_name,
        values=values,
        count=len(values),
    )
