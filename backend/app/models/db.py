"""MongoDB document models (structure only; Motor used for I/O)."""
from typing import Optional, List, Any
from datetime import datetime


def patient_doc(
    case_id: int,
    subject_id: Optional[int] = None,
    age: Optional[float] = None,
    sex: Optional[str] = None,
    bmi: Optional[float] = None,
    **kwargs: Any,
) -> dict:
    """Build a patient document for MongoDB."""
    return {
        "case_id": case_id,
        "subject_id": subject_id,
        "age": age,
        "sex": sex,
        "bmi": bmi,
        "created_at": datetime.utcnow(),
        **kwargs,
    }


def metric_doc(
    case_id: int,
    name: str,
    value: float,
    unit: Optional[str] = None,
    dt: Optional[float] = None,
    **kwargs: Any,
) -> dict:
    """Build a metric (vital/lab) document for MongoDB."""
    return {
        "case_id": case_id,
        "name": name,
        "value": value,
        "unit": unit,
        "dt": dt,
        "created_at": datetime.utcnow(),
        **kwargs,
    }


# Type aliases for clarity
PatientDoc = dict
MetricDoc = dict
