"""Patient and metrics API – delegates to services."""
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
import csv
import io

from app.models.schemas import PatientOut, MetricSummary, HealthMetric
from app.services.patient_service import list_patients, get_patient_by_id, get_patients_for_export
from app.services.dataset import get_metrics_summary as _get_metrics

router = APIRouter(prefix="/api/v1", tags=["patients"])

_PATIENT_OUT_KEYS = (
    "case_id", "age", "sex", "bmi", "height", "weight",
    "preop_hb", "preop_sao2", "preop_gluc", "preop_plt",
    "preop_na", "preop_k", "preop_bun", "preop_cr", "created_at",
)


def _doc_to_patient_out(d: dict) -> PatientOut:
    return PatientOut(
        id=str(d.get("_id")),
        **{k: d.get(k) for k in _PATIENT_OUT_KEYS},
    )


@router.get("/patients", response_model=list[PatientOut])
async def api_list_patients(limit: int = 100, skip: int = 0):
    """List patients. Returns empty list if MongoDB is unavailable."""
    docs = await list_patients(limit=limit, skip=skip)
    return [_doc_to_patient_out(d) for d in docs]


@router.get("/patients/export")
async def export_patients_csv(limit: int = 10000):
    """Export patients as CSV (includes vitals/labs)."""
    rows = await get_patients_for_export(limit=limit)
    out = io.StringIO()
    fieldnames = [
        "id", "case_id", "subject_id", "age", "sex", "bmi", "height", "weight",
        "preop_hb", "preop_sao2", "preop_gluc", "preop_plt", "preop_na", "preop_k",
        "preop_bun", "preop_cr", "created_at",
    ]
    writer = csv.DictWriter(out, fieldnames=fieldnames, extrasaction="ignore")
    writer.writeheader()
    for r in rows:
        writer.writerow({k: (str(v) if k == "created_at" else v) for k, v in r.items()})
    return Response(
        content=out.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=patients.csv"},
    )


@router.get("/patients/{patient_id}", response_model=PatientOut)
async def get_patient(patient_id: str):
    """Get single patient by ID."""
    doc = await get_patient_by_id(patient_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Patient not found")
    return _doc_to_patient_out(doc)


@router.get("/metrics", response_model=MetricSummary)
async def get_metrics_summary():
    """Aggregated metrics for dashboard."""
    data = await _get_metrics()
    return MetricSummary(
        total_patients=data["total_patients"],
        metrics=[HealthMetric(**m) for m in data["metrics"]],
    )
