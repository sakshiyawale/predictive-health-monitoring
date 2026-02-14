"""
End-to-end workflow tests: health, add patients (load data), list/get patients,
metrics, predict, alerts, export, ML status and train.
Runs each workflow in sequence and validates status codes and response shapes.
"""
import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app


@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
        timeout=30.0,
    ) as ac:
        yield ac


@pytest.mark.asyncio
async def test_workflow_health(client: AsyncClient):
    """Workflow: Health check."""
    r = await client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert data["mongodb"] in ("up", "down")
    assert data["model"] in ("loaded", "not_loaded")


@pytest.mark.asyncio
async def test_workflow_load_data_add_patients(client: AsyncClient):
    """Workflow: Load data (add patients) – POST load-data."""
    r = await client.post("/api/v1/load-data", params={"limit": 100})
    assert r.status_code == 200
    data = r.json()
    assert "loaded" in data
    assert "message" in data
    assert isinstance(data["loaded"], int)
    assert data["loaded"] >= 0


@pytest.mark.asyncio
async def test_workflow_list_patients(client: AsyncClient):
    """Workflow: List patients."""
    r = await client.get("/api/v1/patients", params={"limit": 20, "skip": 0})
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    for p in data[:3]:
        assert "id" in p
        assert "case_id" in p or "age" in p or "sex" in p or "bmi" in p


@pytest.mark.asyncio
async def test_workflow_get_patient_by_id(client: AsyncClient):
    """Workflow: Get patient by ID – 200 if exists, 404 if not."""
    list_r = await client.get("/api/v1/patients", params={"limit": 1})
    assert list_r.status_code == 200
    patients = list_r.json()
    if patients:
        patient_id = patients[0]["id"]
        r = await client.get(f"/api/v1/patients/{patient_id}")
        assert r.status_code == 200
        data = r.json()
        assert data["id"] == patient_id
        assert "case_id" in data
    else:
        r = await client.get("/api/v1/patients/000000000000000000000000")
        assert r.status_code == 404


@pytest.mark.asyncio
async def test_workflow_metrics(client: AsyncClient):
    """Workflow: Get metrics summary."""
    r = await client.get("/api/v1/metrics")
    assert r.status_code == 200
    data = r.json()
    assert "total_patients" in data
    assert "metrics" in data
    assert isinstance(data["total_patients"], int)
    assert isinstance(data["metrics"], list)


@pytest.mark.asyncio
async def test_workflow_predict(client: AsyncClient):
    """Workflow: LSTM prediction."""
    r = await client.post(
        "/api/v1/predict",
        json={
            "sequence": [72.0, 71.0, 73.0, 74.0, 72.0, 70.0, 71.0, 73.0, 72.0, 74.0] * 2,
            "metric_name": "heart_rate",
            "horizon": 6,
        },
    )
    assert r.status_code == 200
    data = r.json()
    assert data["metric_name"] == "heart_rate"
    assert data["horizon"] == 6
    assert "predicted_values" in data
    assert len(data["predicted_values"]) == 6
    assert all(isinstance(v, (int, float)) for v in data["predicted_values"])


@pytest.mark.asyncio
async def test_workflow_alerts(client: AsyncClient):
    """Workflow: Alerts list and counts."""
    r = await client.get("/api/v1/alerts", params={"limit": 20})
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    for a in data[:2]:
        assert "patient_id" in a
        assert "alerts" in a
        assert isinstance(a["alerts"], list)

    r2 = await client.get("/api/v1/alerts/counts")
    assert r2.status_code == 200
    counts = r2.json()
    assert "bmi_high" in counts
    assert "bmi_low" in counts
    assert "age_high" in counts
    assert all(isinstance(v, int) for v in counts.values())


@pytest.mark.asyncio
async def test_workflow_export_patients(client: AsyncClient):
    """Workflow: Export patients CSV."""
    r = await client.get("/api/v1/patients/export", params={"limit": 100})
    assert r.status_code == 200
    assert "text/csv" in r.headers.get("content-type", "")
    assert "attachment" in r.headers.get("content-disposition", "").lower()
    text = r.text
    assert "case_id" in text or "id" in text
    lines = text.strip().split("\n")
    assert len(lines) >= 1


@pytest.mark.asyncio
async def test_workflow_ml_status(client: AsyncClient):
    """Workflow: ML status."""
    r = await client.get("/api/v1/ml/status")
    assert r.status_code == 200
    data = r.json()
    assert "model_loaded" in data
    assert "checkpoint_exists" in data
    assert isinstance(data["model_loaded"], bool)
    assert isinstance(data["checkpoint_exists"], bool)


@pytest.mark.asyncio
async def test_workflow_ml_train(client: AsyncClient):
    """Workflow: Trigger ML train."""
    r = await client.post("/api/v1/ml/train")
    assert r.status_code == 200
    data = r.json()
    assert data.get("status") == "started"
    assert "message" in data


@pytest.mark.asyncio
async def test_full_workflow_sequence(client: AsyncClient):
    """Full sequence: health → load-data → patients → metrics → predict → alerts → export → ml."""
    # 1. Health
    r = await client.get("/health")
    assert r.status_code == 200

    # 2. Load data (may load 0 if no CSV/DB)
    r = await client.post("/api/v1/load-data", params={"limit": 50})
    assert r.status_code == 200
    assert "loaded" in r.json()

    # 3. Patients
    r = await client.get("/api/v1/patients?limit=10")
    assert r.status_code == 200
    assert isinstance(r.json(), list)

    # 4. Metrics
    r = await client.get("/api/v1/metrics")
    assert r.status_code == 200
    m = r.json()
    assert "total_patients" in m and "metrics" in m

    # 5. Predict
    r = await client.post(
        "/api/v1/predict",
        json={"sequence": [70.0] * 24, "metric_name": "heart_rate", "horizon": 6},
    )
    assert r.status_code == 200
    assert len(r.json()["predicted_values"]) == 6

    # 6. Alerts
    r = await client.get("/api/v1/alerts?limit=5")
    assert r.status_code == 200
    r = await client.get("/api/v1/alerts/counts")
    assert r.status_code == 200

    # 7. Export
    r = await client.get("/api/v1/patients/export?limit=10")
    assert r.status_code == 200
    assert "text/csv" in r.headers.get("content-type", "")

    # 8. ML
    r = await client.get("/api/v1/ml/status")
    assert r.status_code == 200
    r = await client.post("/api/v1/ml/train")
    assert r.status_code == 200
    assert r.json().get("status") == "started"
