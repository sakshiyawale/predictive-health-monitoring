"""Load CSV datasets into MongoDB using Pandas."""
import logging
from pathlib import Path
from typing import Optional

import pandas as pd
from pymongo.errors import ServerSelectionTimeoutError

from app.models.db import patient_doc
from app.services.database import get_db

logger = logging.getLogger(__name__)

def _data_path(filename: str) -> Path:
    from app.config import get_settings
    s = get_settings()
    if s.data_dir:
        return Path(s.data_dir) / filename
    base = Path(__file__).resolve().parent.parent.parent.parent
    return base / "data" / filename


async def load_clinical_into_mongo(
    csv_path: Optional[str] = None,
    limit: Optional[int] = None,
) -> int:
    """
    Load VitalDB clinical_data.csv (or similar) into MongoDB patients + metrics.
    Expects columns like caseid, age, sex, bmi, etc.
    """
    path = Path(csv_path) if csv_path else _data_path("clinical_data.csv")
    if not path.exists():
        logger.warning("Clinical CSV not found: %s. Run scripts/download_data.py first.", path)
        return 0

    db = await get_db()
    df = pd.read_csv(path, nrows=limit)
    # Normalize column names to lowercase
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # Numeric clinical columns to store (exclude age, bmi – passed explicitly)
    num_cols_extra = [
        "height", "weight",
        "preop_hb", "preop_sao2", "preop_gluc", "preop_plt",
        "preop_na", "preop_k", "preop_bun", "preop_cr",
        "preop_alb", "preop_ast", "preop_alt", "preop_pt", "preop_aptt",
    ]
    patients = []
    for _, row in df.iterrows():
        case_id = row.get("caseid", row.get("case_id"))
        if pd.isna(case_id):
            continue
        age_val = pd.to_numeric(row.get("age"), errors="coerce") if "age" in row else None
        bmi_val = pd.to_numeric(row.get("bmi"), errors="coerce") if "bmi" in row else None
        extra = {}
        for col in num_cols_extra:
            if col in row and pd.notna(row.get(col)):
                v = pd.to_numeric(row[col], errors="coerce")
                if pd.notna(v):
                    extra[col] = float(v)
        doc = patient_doc(
            case_id=int(case_id),
            subject_id=int(row["subjectid"]) if "subjectid" in row and pd.notna(row.get("subjectid")) else None,
            age=float(age_val) if pd.notna(age_val) else None,
            sex=str(row["sex"]) if "sex" in row and pd.notna(row.get("sex")) else None,
            bmi=float(bmi_val) if pd.notna(bmi_val) else None,
            **extra,
        )
        patients.append(doc)

    if patients:
        try:
            for doc in patients:
                await db.patients.update_one(
                    {"case_id": doc["case_id"]},
                    {"$set": doc},
                    upsert=True,
                )
        except (ServerSelectionTimeoutError, Exception) as e:
            logger.warning("MongoDB write failed: %s", e)
            return 0
    return len(patients)


async def get_metrics_summary() -> dict:
    """Aggregate metrics from MongoDB for dashboard. Fallback when MongoDB is down."""
    try:
        db = await get_db()
        total = await db.patients.count_documents({})
        pipeline = [
            {"$group": {"_id": "$name", "avg": {"$avg": "$value"}, "unit": {"$first": "$unit"}}},
            {"$limit": 20},
        ]
        cursor = db.metrics.aggregate(pipeline)
        metrics = []
        async for doc in cursor:
            metrics.append({
                "name": doc["_id"],
                "value": round(doc["avg"], 2),
                "unit": doc.get("unit"),
            })
        if not metrics and total > 0:
            pipeline_pat = [
                {"$match": {"age": {"$exists": True, "$ne": None}}},
                {"$group": {"_id": None, "avg_age": {"$avg": "$age"}, "avg_bmi": {"$avg": "$bmi"}}},
            ]
            async for doc in db.patients.aggregate(pipeline_pat):
                if doc.get("avg_age") is not None:
                    metrics.append({"name": "age_avg", "value": round(doc["avg_age"], 2), "unit": "years"})
                if doc.get("avg_bmi") is not None:
                    metrics.append({"name": "bmi_avg", "value": round(doc["avg_bmi"], 2), "unit": "kg/m²"})
        return {"total_patients": total, "metrics": metrics}
    except (ServerSelectionTimeoutError, Exception) as e:
        logger.warning("MongoDB unavailable for metrics: %s", e)
        return {"total_patients": 0, "metrics": []}
