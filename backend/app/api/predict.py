"""Prediction API (LSTM) – supports per-patient vitals and explainability."""
from fastapi import APIRouter
from app.models.schemas import (
    PredictionRequest,
    PredictionResponse,
    PredictionExplanation,
)
from app.ml.inference import predict_with_explanation
from app.services.vitals_service import get_vitals_for_patient

router = APIRouter(prefix="/api/v1", tags=["predict"])


@router.post("/predict", response_model=PredictionResponse)
async def predict(req: PredictionRequest):
    """Return LSTM-predicted next values. Use stored vitals if patient_id given."""
    seq = req.sequence if req.sequence is not None and len(req.sequence) >= 6 else None
    if seq is None and req.patient_id:
        seq = await get_vitals_for_patient(
            req.patient_id,
            name=req.metric_name,
            limit=48,
        )
    if seq is None or len(seq) < 6:
        last = seq[-1] if seq else 70.0
        seq = [last] * (24 - len(seq)) + list(seq) if seq else [70.0] * 24
    pred, explanation = predict_with_explanation(
        sequence=seq,
        metric_name=req.metric_name,
        horizon=req.horizon,
    )
    return PredictionResponse(
        metric_name=req.metric_name,
        predicted_values=pred,
        horizon=req.horizon,
        explanation=PredictionExplanation(**explanation),
    )
