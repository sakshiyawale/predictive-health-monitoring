"""Pydantic schemas for API request/response."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class HealthMetric(BaseModel):
    """Single vital/lab metric."""
    name: str
    value: float
    unit: Optional[str] = None
    timestamp: Optional[datetime] = None


class PatientOut(BaseModel):
    """Patient summary for API – includes vitals/labs used for monitoring and model context."""
    id: str
    case_id: Optional[int] = None
    age: Optional[float] = None
    sex: Optional[str] = None
    bmi: Optional[float] = None
    height: Optional[float] = None
    weight: Optional[float] = None
    # Preop labs / vitals (VitalDB clinical_data)
    preop_hb: Optional[float] = None   # Hemoglobin (g/dL)
    preop_sao2: Optional[float] = None # SpO2 / oxygen saturation
    preop_gluc: Optional[float] = None # Glucose
    preop_plt: Optional[float] = None  # Platelets
    preop_na: Optional[float] = None   # Sodium
    preop_k: Optional[float] = None    # Potassium
    preop_bun: Optional[float] = None  # BUN
    preop_cr: Optional[float] = None   # Creatinine
    # Note: continuous heart rate is in VitalDB vital files, not in clinical CSV; LSTM is trained on separate HR series
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class MetricSummary(BaseModel):
    """Aggregated metrics summary."""
    total_patients: int
    metrics: List[HealthMetric] = []
    risk_distribution: Optional[dict] = None


class PredictionRequest(BaseModel):
    """Request for LSTM prediction."""
    patient_id: Optional[str] = None
    sequence: Optional[List[float]] = None  # past values for one signal
    metric_name: str = "heart_rate"
    horizon: int = Field(default=6, ge=1, le=48)  # steps ahead


class PredictionExplanation(BaseModel):
    """Explainability: why this prediction (for clinician trust)."""
    trend: str  # "stable" | "rising" | "falling"
    inputs_used: int
    message: Optional[str] = None


class PredictionResponse(BaseModel):
    """LSTM prediction result with optional explainability."""
    metric_name: str
    predicted_values: List[float]
    horizon: int
    confidence_interval: Optional[List[tuple]] = None
    explanation: Optional[PredictionExplanation] = None


class VitalReading(BaseModel):
    """Single vital reading (e.g. heart rate at time t)."""
    name: str
    value: float
    dt: Optional[float] = None


class VitalReadingsOut(BaseModel):
    """Time-series vitals for a patient."""
    patient_id: str
    metric_name: str
    values: List[float]
    count: int


class AlertItem(BaseModel):
    """Single alert (e.g. bmi_high)."""
    type: str
    value: float
    threshold: float


class PatientAlertOut(BaseModel):
    """Patient with list of alerts."""
    patient_id: str
    case_id: Optional[int] = None
    age: Optional[float] = None
    bmi: Optional[float] = None
    alerts: List[AlertItem] = []


class HealthDetail(BaseModel):
    """Health check with dependency status."""
    status: str
    mongodb: str
    model: str
