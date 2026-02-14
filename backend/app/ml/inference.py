"""LSTM inference: load model and run prediction."""
import os
from pathlib import Path
from typing import List, Optional

import numpy as np
import torch

from app.config import get_settings
from app.ml.lstm_model import LSTMPredictor

_model: Optional[LSTMPredictor] = None
_device = torch.device("cpu")
_seq_len = 24
_output_steps = 6


def _model_path() -> Path:
    base = Path(__file__).resolve().parent
    return base / "checkpoints" / "lstm_best.pt"


def get_predictor() -> Optional[LSTMPredictor]:
    """Load and cache LSTM model if checkpoint exists."""
    global _model, _device, _seq_len, _output_steps
    s = get_settings()
    _seq_len = s.lstm_seq_len
    path = _model_path()
    if not path.exists():
        _output_steps = min(48, s.lstm_seq_len)
        return None
    state = torch.load(path, map_location="cpu")
    # Infer output_steps from saved fc.weight shape (checkpoint may use 6)
    if "fc.weight" in state:
        _output_steps = int(state["fc.weight"].shape[0])
    else:
        _output_steps = min(6, s.lstm_seq_len)
    _model = LSTMPredictor(
        input_size=1,
        hidden_size=s.lstm_hidden,
        num_layers=2,
        output_steps=_output_steps,
    )
    _model.load_state_dict(state)
    _model.eval()
    return _model


def _compute_trend(sequence: List[float], window: int = 6) -> str:
    """Simple explainability: trend from last `window` values (slope)."""
    if len(sequence) < window or window < 2:
        return "stable"
    arr = np.array(sequence[-window:], dtype=np.float32)
    x = np.arange(len(arr), dtype=np.float32)
    slope = np.polyfit(x, arr, 1)[0]
    if slope > 0.5:
        return "rising"
    if slope < -0.5:
        return "falling"
    return "stable"


def predict_sequence(
    sequence: List[float],
    metric_name: str = "heart_rate",
    horizon: int = 6,
) -> List[float]:
    """
    Predict next `horizon` values from past sequence.
    If model not trained, returns simple persistence (last value repeated).
    """
    global _model, _seq_len, _output_steps
    if _model is None:
        get_predictor()
    seq = np.array(sequence, dtype=np.float32)
    if len(seq) < _seq_len:
        # pad with first value
        pad = np.full(_seq_len - len(seq), seq[0] if len(seq) else 0.0, dtype=np.float32)
        seq = np.concatenate([pad, seq])
    else:
        seq = seq[-_seq_len:]
    seq = seq.reshape(1, _seq_len, 1)
    t = torch.from_numpy(seq).to(_device)
    with torch.no_grad():
        if _model is not None:
            out = _model(t)
            pred = out[0].cpu().numpy().tolist()
        else:
            pred = [float(sequence[-1])] * min(horizon, _output_steps)
    return pred[:horizon]


def _compute_trend(sequence: list, window: int = 6) -> str:
    """Simple explainability: trend from last `window` values (slope)."""
    if len(sequence) < window or window < 2:
        return "stable"
    arr = np.array(sequence[-window:], dtype=np.float32)
    x = np.arange(len(arr), dtype=np.float32)
    slope = float(np.polyfit(x, arr, 1)[0])
    if slope > 0.5:
        return "rising"
    if slope < -0.5:
        return "falling"
    return "stable"


def predict_with_explanation(
    sequence: List[float],
    metric_name: str = "heart_rate",
    horizon: int = 6,
) -> tuple:
    """Return (predictions, explanation_dict)."""
    pred = predict_sequence(sequence, metric_name, horizon)
    trend = _compute_trend(sequence)
    n = len(sequence)
    explanation = {
        "trend": trend,
        "inputs_used": n,
        "message": f"Based on last {n} readings; trend: {trend}.",
    }
    return pred, explanation


def predict_with_explanation(
    sequence: List[float],
    metric_name: str = "heart_rate",
    horizon: int = 6,
) -> tuple[List[float], dict]:
    """Return (predictions, explanation_dict)."""
    pred = predict_sequence(sequence, metric_name, horizon)
    trend = _compute_trend(sequence)
    n = len(sequence)
    explanation = {
        "trend": trend,
        "inputs_used": n,
        "message": f"Based on last {n} readings; trend: {trend}.",
    }
    return pred, explanation
