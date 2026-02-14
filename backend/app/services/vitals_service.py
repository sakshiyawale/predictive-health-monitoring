"""Vitals time-series storage and retrieval – per-patient metrics for prediction."""
from typing import List, Optional
from app.services.database import get_db
from app.services.patient_service import get_patient_by_id
from app.models.db import metric_doc
from pymongo.errors import ServerSelectionTimeoutError


async def add_vital(patient_id: str, name: str, value: float, dt: Optional[float] = None) -> bool:
    """Append one vital reading for a patient. Uses patient's case_id for storage."""
    try:
        patient = await get_patient_by_id(patient_id)
        if not patient:
            return False
        case_id = patient.get("case_id")
        if case_id is None:
            return False
        db = await get_db()
        import time
        doc = metric_doc(case_id=case_id, name=name, value=value, dt=dt if dt is not None else time.time())
        await db.metrics.insert_one(doc)
        return True
    except (ServerSelectionTimeoutError, Exception):
        return False


async def get_vitals_for_patient(
    patient_id: str,
    name: str = "heart_rate",
    limit: int = 100,
) -> List[float]:
    """Return last `limit` values for a metric, newest last (for LSTM input order)."""
    try:
        patient = await get_patient_by_id(patient_id)
        if not patient:
            return []
        case_id = patient.get("case_id")
        if case_id is None:
            return []
        db = await get_db()
        cursor = (
            db.metrics.find({"case_id": case_id, "name": name})
            .sort("dt", 1)
            .limit(limit)
        )
        out = []
        async for doc in cursor:
            out.append(float(doc["value"]))
        return out
    except (ServerSelectionTimeoutError, Exception):
        return []


async def get_vitals_for_case_id(case_id: int, name: str = "heart_rate", limit: int = 100) -> List[float]:
    """Return last `limit` values for a case_id (when patient doc not needed)."""
    try:
        db = await get_db()
        cursor = (
            db.metrics.find({"case_id": case_id, "name": name})
            .sort("dt", 1)
            .limit(limit)
        )
        return [float(d["value"]) async for d in cursor]
    except (ServerSelectionTimeoutError, Exception):
        return []
