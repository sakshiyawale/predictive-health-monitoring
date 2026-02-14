"""Alert rules – flag patients outside safe ranges (configurable thresholds)."""
from typing import List, Optional
from app.services.database import get_db
from pymongo.errors import ServerSelectionTimeoutError

# Default thresholds (can move to config later)
THRESHOLDS = {
    "bmi_high": 30,
    "bmi_low": 18.5,
    "age_high": 80,
}


async def get_alerts(limit: int = 50) -> List[dict]:
    """Return patients that breach thresholds (e.g. BMI > 30, age > 80)."""
    try:
        db = await get_db()
        cursor = db.patients.find({
            "$or": [
                {"bmi": {"$gt": THRESHOLDS["bmi_high"]}},
                {"bmi": {"$lt": THRESHOLDS["bmi_low"], "$exists": True, "$ne": None}},
                {"age": {"$gt": THRESHOLDS["age_high"]}},
            ]
        }).limit(limit)
        out = []
        async for doc in cursor:
            alerts = []
            if doc.get("bmi") is not None:
                if doc["bmi"] > THRESHOLDS["bmi_high"]:
                    alerts.append({"type": "bmi_high", "value": doc["bmi"], "threshold": THRESHOLDS["bmi_high"]})
                elif doc["bmi"] < THRESHOLDS["bmi_low"]:
                    alerts.append({"type": "bmi_low", "value": doc["bmi"], "threshold": THRESHOLDS["bmi_low"]})
            if doc.get("age") is not None and doc["age"] > THRESHOLDS["age_high"]:
                alerts.append({"type": "age_high", "value": doc["age"], "threshold": THRESHOLDS["age_high"]})
            if alerts:
                out.append({
                    "patient_id": str(doc["_id"]),
                    "case_id": doc.get("case_id"),
                    "age": doc.get("age"),
                    "bmi": doc.get("bmi"),
                    "alerts": alerts,
                })
        return out
    except (ServerSelectionTimeoutError, Exception):
        return []


async def get_alerts_for_patient(patient_id: str) -> Optional[dict]:
    """Return alert summary for one patient, or None if not found / no alerts."""
    try:
        from bson import ObjectId
        db = await get_db()
        doc = await db.patients.find_one({"_id": ObjectId(patient_id)})
        if not doc:
            return None
        alerts = []
        if doc.get("bmi") is not None:
            if doc["bmi"] > THRESHOLDS["bmi_high"]:
                alerts.append({"type": "bmi_high", "value": doc["bmi"], "threshold": THRESHOLDS["bmi_high"]})
            elif doc["bmi"] < THRESHOLDS["bmi_low"]:
                alerts.append({"type": "bmi_low", "value": doc["bmi"], "threshold": THRESHOLDS["bmi_low"]})
        if doc.get("age") is not None and doc["age"] > THRESHOLDS["age_high"]:
            alerts.append({"type": "age_high", "value": doc["age"], "threshold": THRESHOLDS["age_high"]})
        return {
            "patient_id": str(doc["_id"]),
            "case_id": doc.get("case_id"),
            "age": doc.get("age"),
            "bmi": doc.get("bmi"),
            "alerts": alerts,
        }
    except (ServerSelectionTimeoutError, Exception):
        return None


async def get_alert_counts() -> dict:
    """Count of patients per alert type (for dashboard badges)."""
    try:
        db = await get_db()
        bmi_high = await db.patients.count_documents({"bmi": {"$gt": THRESHOLDS["bmi_high"]}})
        bmi_low = await db.patients.count_documents({"bmi": {"$lt": THRESHOLDS["bmi_low"], "$exists": True, "$ne": None}})
        age_high = await db.patients.count_documents({"age": {"$gt": THRESHOLDS["age_high"]}})
        return {"bmi_high": bmi_high, "bmi_low": bmi_low, "age_high": age_high}
    except (ServerSelectionTimeoutError, Exception):
        return {"bmi_high": 0, "bmi_low": 0, "age_high": 0}
