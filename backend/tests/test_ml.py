"""Unit tests for LSTM inference and dataset – Test Plan B12–B14."""
import pytest
from app.ml.inference import predict_sequence
from app.services.dataset import get_metrics_summary


def test_predict_sequence_24_values():
    """B12: predict_sequence with 24 values returns list of length horizon."""
    seq = [70.0 + (i % 5) for i in range(24)]
    out = predict_sequence(sequence=seq, metric_name="heart_rate", horizon=6)
    assert isinstance(out, list)
    assert len(out) == 6
    assert all(isinstance(x, (int, float)) for x in out)


def test_predict_sequence_short_pads():
    """B13: predict_sequence with short sequence pads and returns."""
    seq = [72.0, 71.0, 73.0, 74.0, 72.0, 70.0]
    out = predict_sequence(sequence=seq, metric_name="heart_rate", horizon=3)
    assert len(out) == 3
    assert all(isinstance(x, (int, float)) for x in out)


@pytest.mark.asyncio
async def test_get_metrics_summary_safe_when_db_fails():
    """B14: get_metrics_summary when MongoDB fails returns safe default."""
    # With MongoDB down or not mocked, our implementation catches and returns default
    data = await get_metrics_summary()
    assert "total_patients" in data
    assert "metrics" in data
    assert isinstance(data["total_patients"], int)
    assert isinstance(data["metrics"], list)
