"""ML training and status API."""
from pathlib import Path
from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel
from app.config import get_settings
from app.ml.inference import get_predictor
from app.ml import train as train_module

router = APIRouter(prefix="/api/v1", tags=["ml"])


class TrainResponse(BaseModel):
    status: str
    message: str


def _run_training():
    s = get_settings()
    train_module.train_lstm(
        seq_len=s.lstm_seq_len,
        output_steps=min(6, s.lstm_seq_len),
        hidden_size=s.lstm_hidden,
        epochs=s.lstm_epochs,
    )


def _checkpoints_dir() -> Path:
    return Path(__file__).resolve().parent.parent / "ml" / "checkpoints"


@router.get("/ml/status")
async def ml_status():
    """Return whether LSTM model is loaded (trained)."""
    predictor = get_predictor()
    ckpt = _checkpoints_dir() / "lstm_best.pt"
    return {
        "model_loaded": predictor is not None,
        "checkpoint_exists": ckpt.exists(),
    }


@router.get("/ml/models")
async def list_models():
    """List available model versions (checkpoint files) for rollback/A/B."""
    d = _checkpoints_dir()
    if not d.exists():
        return {"models": []}
    models = []
    for f in sorted(d.glob("lstm*.pt"), key=lambda p: p.stat().st_mtime, reverse=True):
        models.append({"id": f.stem, "path": str(f.name), "modified": f.stat().st_mtime})
    return {"models": models}


@router.post("/ml/train", response_model=TrainResponse)
async def trigger_train(background_tasks: BackgroundTasks):
    """Trigger LSTM training in background."""
    background_tasks.add_task(_run_training)
    return TrainResponse(status="started", message="Training started in background.")


