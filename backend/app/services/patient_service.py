"""Patient business logic – single place for patient queries."""
from typing import Optional, List, Any
from app.services.database import get_db
from pymongo.errors import ServerSelectionTimeoutError


async def list_patients(limit: int = 100, skip: int = 0) -> List[dict]:
    try:
        db = await get_db()
        cursor = db.patients.find({}).skip(skip).limit(limit).sort("case_id", 1)
        return [doc async for doc in cursor]
    except (ServerSelectionTimeoutError, Exception):
        return []


async def get_patient_by_id(patient_id: str) -> Optional[dict]:
    try:
        from bson import ObjectId
        db = await get_db()
        doc = await db.patients.find_one({"_id": ObjectId(patient_id)})
        return doc
    except Exception:
        return None


async def count_patients() -> int:
    try:
        db = await get_db()
        return await db.patients.count_documents({})
    except (ServerSelectionTimeoutError, Exception):
        return 0


async def get_patients_for_export(limit: int = 10000) -> List[dict]:
    """Patients as list of dicts for CSV export (no _id as ObjectId)."""
    try:
        db = await get_db()
        cursor = db.patients.find({}).limit(limit).sort("case_id", 1)
        out = []
        async for doc in cursor:
            d = dict(doc)
            d["id"] = str(d.pop("_id", ""))
            out.append(d)
        return out
    except (ServerSelectionTimeoutError, Exception):
        return []
