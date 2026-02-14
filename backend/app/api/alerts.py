"""Alerts API – patients outside safe thresholds."""
from fastapi import APIRouter
from app.models.schemas import PatientAlertOut, AlertItem
from app.services.alerts_service import get_alerts, get_alert_counts, get_alerts_for_patient

router = APIRouter(prefix="/api/v1", tags=["alerts"])


@router.get("/alerts", response_model=list[PatientAlertOut])
async def list_alerts(limit: int = 50):
    """List patients with at least one alert (e.g. BMI > 30, age > 80)."""
    items = await get_alerts(limit=limit)
    return [
        PatientAlertOut(
            patient_id=x["patient_id"],
            case_id=x.get("case_id"),
            age=x.get("age"),
            bmi=x.get("bmi"),
            alerts=[AlertItem(**a) for a in x["alerts"]],
        )
        for x in items
    ]


@router.get("/alerts/counts")
async def alert_counts():
    """Count of patients per alert type (for dashboard badges)."""
    return await get_alert_counts()


@router.get("/patients/{patient_id}/alerts", response_model=PatientAlertOut | None)
async def get_patient_alerts(patient_id: str):
    """Alerts for a single patient (for patient detail page)."""
    item = await get_alerts_for_patient(patient_id)
    if item is None:
        return None
    return PatientAlertOut(
        patient_id=item["patient_id"],
        case_id=item.get("case_id"),
        age=item.get("age"),
        bmi=item.get("bmi"),
        alerts=[AlertItem(**a) for a in item["alerts"]],
    )
