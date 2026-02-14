# Predictive Health Monitoring App – Test Plan

## 1. Backend (FastAPI) – API & Services

### 1.1 Root & Health
| ID | Description | Method | Endpoint | Expected |
|----|-------------|--------|----------|----------|
| B01 | Root returns service info | GET | / | 200, `service` and `docs` in body |
| B02 | Health check returns ok | GET | /health | 200, `{"status": "ok"}` |

### 1.2 Patients & Metrics (MongoDB-dependent)
| ID | Description | Method | Endpoint | Expected |
|----|-------------|--------|----------|----------|
| B03 | List patients returns array | GET | /api/v1/patients | 200, JSON array (empty when DB down) |
| B04 | List patients respects limit/skip | GET | /api/v1/patients?limit=5&skip=0 | 200, ≤5 items |
| B05 | Metrics summary returns total_patients and metrics | GET | /api/v1/metrics | 200, `total_patients`, `metrics` (empty when DB down) |

### 1.3 Prediction (LSTM)
| ID | Description | Method | Endpoint | Expected |
|----|-------------|--------|----------|----------|
| B06 | Predict with sequence returns predicted_values | POST | /api/v1/predict | 200, `metric_name`, `predicted_values`, `horizon` |
| B07 | Predict with empty sequence uses default (70) | POST | /api/v1/predict | 200, horizon values in body |
| B08 | Predict validates horizon in range | POST | /api/v1/predict | 200 for horizon 1–48 |

### 1.4 ML Status & Train
| ID | Description | Method | Endpoint | Expected |
|----|-------------|--------|----------|----------|
| B09 | ML status returns model_loaded and checkpoint_exists | GET | /api/v1/ml/status | 200, boolean fields |
| B10 | Train triggers and returns started | POST | /api/v1/ml/train | 200, `status: "started"` |

### 1.5 Load Data
| ID | Description | Method | Endpoint | Expected |
|----|-------------|--------|----------|----------|
| B11 | Load data returns loaded count | POST | /api/v1/load-data | 200, `loaded`, `message` (0 when DB down or no CSV) |

### 1.6 Unit – LSTM Inference
| ID | Description | Input | Expected |
|----|-------------|--------|----------|
| B12 | predict_sequence with 24 values returns list of length horizon | list of 24 floats, horizon=6 | list of 6 floats |
| B13 | predict_sequence with short sequence pads and returns | list of 6 floats, horizon=3 | list of 3 floats |

### 1.7 Unit – Dataset Service
| ID | Description | Condition | Expected |
|----|-------------|------------|----------|
| B14 | get_metrics_summary when MongoDB fails returns safe default | MongoDB raises | `total_patients: 0`, `metrics: []` |

---

## 2. Frontend (React) – Components & Pages

### 2.1 App
| ID | Description | Expected |
|----|-------------|----------|
| F01 | App renders without crashing | No throw |
| F02 | App shows "Predictive Health Monitoring" heading | Heading text present |

### 2.2 Dashboard
| ID | Description | Expected |
|----|-------------|----------|
| F03 | Dashboard renders | No throw |
| F04 | Dashboard shows loading or content (metrics/overview) | Loading text or overview content |

### 2.3 MetricCards
| ID | Description | Expected |
|----|-------------|----------|
| F05 | MetricCards renders with empty metrics | Renders nothing or empty |
| F06 | MetricCards renders with sample metrics | Cards show name and value |

### 2.4 PredictionCard
| ID | Description | Expected |
|----|-------------|----------|
| F07 | PredictionCard has input and Predict button | Input and button present |
| F08 | PredictionCard submit with valid sequence shows result or error | Result/error area updates |

### 2.5 API Service
| ID | Description | Expected |
|----|-------------|----------|
| F09 | getMetricsSummary returns promise resolving to object | Mock: returns `{ total_patients, metrics }` |
| F10 | getPrediction with sequence returns prediction | Mock: returns `{ predicted_values }` |

---

## 3. Integration / Smoke

| ID | Description | Expected |
|----|-------------|----------|
| I01 | Backend starts and /health returns 200 | curl or TestClient |
| I02 | Frontend builds successfully | npm run build exits 0 |
| I03 | GET /api/v1/metrics without MongoDB returns 200 | No 500 |

---

## 4. Workflow Tests (Backend)

End-to-end workflow tests in `backend/tests/test_workflows.py`:

| Workflow | Test | What it checks |
|----------|------|----------------|
| Health | `test_workflow_health` | GET /health → status, mongodb, model |
| Add patients | `test_workflow_load_data_add_patients` | POST /api/v1/load-data → loaded count |
| List patients | `test_workflow_list_patients` | GET /api/v1/patients → list with id, case_id, etc. |
| Get patient | `test_workflow_get_patient_by_id` | GET /api/v1/patients/{id} → 200 or 404 |
| Metrics | `test_workflow_metrics` | GET /api/v1/metrics → total_patients, metrics |
| Predict | `test_workflow_predict` | POST /api/v1/predict → predicted_values (6) |
| Alerts | `test_workflow_alerts` | GET /api/v1/alerts, /api/v1/alerts/counts |
| Export | `test_workflow_export_patients` | GET /api/v1/patients/export → CSV |
| ML status | `test_workflow_ml_status` | GET /api/v1/ml/status → model_loaded, checkpoint_exists |
| ML train | `test_workflow_ml_train` | POST /api/v1/ml/train → status started |
| Full sequence | `test_full_workflow_sequence` | All above in one run |

Run: `cd backend && pytest tests/test_workflows.py -v`

## 5. Test Execution

- **Backend (all):** `cd backend && ./venv/bin/pytest tests/ -v`
- **Backend (workflows only):** `cd backend && pytest tests/test_workflows.py -v`
- **Frontend:** `cd frontend && CI=true npm test -- --watchAll=false`
- **Smoke:** Run backend, then `curl http://localhost:8000/health`; `npm run build` in frontend

### Last run summary

| Suite        | Command                          | Result        |
|-------------|-----------------------------------|---------------|
| Backend API | `pytest tests/ -v`                | 14 passed     |
| Backend workflows | `pytest tests/test_workflows.py -v` | 11 passed |
| Frontend    | `npm test -- --watchAll=false`     | 12 passed     |
| Frontend build | `npm run build`                 | Build OK      |
