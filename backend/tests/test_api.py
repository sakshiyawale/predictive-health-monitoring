"""API endpoint tests – Test Plan B01–B11."""
import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app


@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


@pytest.mark.asyncio
async def test_root(client: AsyncClient):
    """B01: Root returns service info."""
    r = await client.get("/")
    assert r.status_code == 200
    data = r.json()
    assert "service" in data
    assert "docs" in data


@pytest.mark.asyncio
async def test_health(client: AsyncClient):
    """B02: Health check returns ok and dependency status."""
    r = await client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert "mongodb" in data
    assert "model" in data


@pytest.mark.asyncio
async def test_list_patients_returns_array(client: AsyncClient):
    """B03: List patients returns array (empty when DB down)."""
    r = await client.get("/api/v1/patients")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_list_patients_limit_skip(client: AsyncClient):
    """B04: List patients respects limit/skip."""
    r = await client.get("/api/v1/patients?limit=5&skip=0")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) <= 5


@pytest.mark.asyncio
async def test_metrics_summary_structure(client: AsyncClient):
    """B05: Metrics summary returns total_patients and metrics."""
    r = await client.get("/api/v1/metrics")
    assert r.status_code == 200
    data = r.json()
    assert "total_patients" in data
    assert "metrics" in data
    assert isinstance(data["metrics"], list)


@pytest.mark.asyncio
async def test_predict_returns_predicted_values(client: AsyncClient):
    """B06: Predict with sequence returns predicted_values."""
    r = await client.post(
        "/api/v1/predict",
        json={
            "sequence": [70.0] * 24,
            "metric_name": "heart_rate",
            "horizon": 6,
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert "metric_name" in data
    assert "predicted_values" in data
    assert "horizon" in data
    assert data["horizon"] == 6
    assert len(data["predicted_values"]) == 6


@pytest.mark.asyncio
async def test_predict_empty_sequence_uses_default(client: AsyncClient):
    """B07: Predict with empty sequence uses default (70)."""
    r = await client.post(
        "/api/v1/predict",
        json={"metric_name": "heart_rate", "horizon": 4},
    )
    assert r.status_code == 200
    data = r.json()
    assert len(data["predicted_values"]) == 4


@pytest.mark.asyncio
async def test_predict_horizon_in_range(client: AsyncClient):
    """B08: Predict validates horizon in range."""
    r = await client.post(
        "/api/v1/predict",
        json={"sequence": [72.0] * 12, "metric_name": "heart_rate", "horizon": 1},
    )
    assert r.status_code == 200
    assert len(r.json()["predicted_values"]) == 1


@pytest.mark.asyncio
async def test_ml_status(client: AsyncClient):
    """B09: ML status returns model_loaded and checkpoint_exists."""
    r = await client.get("/api/v1/ml/status")
    assert r.status_code == 200
    data = r.json()
    assert "model_loaded" in data
    assert "checkpoint_exists" in data
    assert isinstance(data["model_loaded"], bool)
    assert isinstance(data["checkpoint_exists"], bool)


@pytest.mark.asyncio
async def test_ml_train_returns_started(client: AsyncClient):
    """B10: Train triggers and returns started."""
    r = await client.post("/api/v1/ml/train")
    assert r.status_code == 200
    data = r.json()
    assert data.get("status") == "started"
    assert "message" in data


@pytest.mark.asyncio
async def test_load_data_returns_loaded(client: AsyncClient):
    """B11: Load data returns loaded count."""
    r = await client.post("/api/v1/load-data")
    assert r.status_code == 200
    data = r.json()
    assert "loaded" in data
    assert "message" in data
    assert isinstance(data["loaded"], int)
