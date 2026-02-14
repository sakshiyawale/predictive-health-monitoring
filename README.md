# Predictive Health Monitoring App

Full-stack health monitoring application with **LSTM-based predictions**, **FastAPI** backend, **React** dashboard, **MongoDB** storage, and **Docker** deployment.

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React (JavaScript), Chart.js / Recharts |
| Backend | FastAPI (Python) |
| ML | LSTM (PyTorch/TensorFlow), Pandas, scikit-learn |
| Database | MongoDB |
| Deployment | Docker, Docker Compose |

## Project Structure

```
Predictive Health Monitoring app/
├── docker-compose.yml          # Backend, frontend, MongoDB
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py             # FastAPI app
│       ├── config.py           # Settings, MongoDB URL
│       ├── api/                # REST routes (patients, predictions, metrics)
│       ├── models/             # Pydantic schemas, MongoDB document models
│       ├── services/           # MongoDB, dataset load
│       └── ml/                 # LSTM model, training, inference
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   └── src/
│       ├── App.js
│       ├── components/         # Dashboard, charts, prediction cards
│       ├── pages/
│       └── services/          # API client
├── data/                      # Fetched CSVs (VitalDB, UCI)
└── scripts/                   # download_data.py, prepare_ts_data.py
```

## Quick Start

### With Docker (recommended)

```bash
# Build and run all services
docker-compose up --build

# Backend: http://localhost:8000
# Frontend: http://localhost:3000
# API docs: http://localhost:8000/docs
```

### Local development

**Backend**

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
# Set MONGODB_URI and run: uvicorn app.main:app --reload
```

**Frontend**

```bash
cd frontend
npm install
npm start
```

**MongoDB**  
Run MongoDB locally or use Docker: `docker run -d -p 27017:27017 mongo:7`

### Load dataset and train LSTM

From **project root**:

```bash
python3 scripts/download_data.py   # Fetches VitalDB clinical_data.csv + UCI heart.csv
python3 scripts/prepare_ts_data.py  # Builds data/ts_heart_rate.csv (synthetic if no lab_data)
```

Then start the backend and:

1. **Load patients into MongoDB:** `POST http://localhost:8000/api/v1/load-data` (optional `?limit=2000`).
2. **Train LSTM:** `POST http://localhost:8000/api/v1/ml/train` (runs in background), or run from backend: `python -c "from app.ml.train import train_lstm; train_lstm()"`.

## Dataset

- **VitalDB** (PhysioNet): clinical_data.csv — perioperative clinical parameters (6,388 cases).
- **UCI Heart Disease**: heart.csv — Cleveland heart disease classification (303 samples).
- **Time series**: Generated from VitalDB lab_data or synthetic vitals for LSTM sequence prediction.

## API Overview

- `GET /health` — Health check with MongoDB and model status
- `GET /api/v1/patients` — List patients
- `GET /api/v1/patients/{id}` — Patient detail
- `GET /api/v1/patients/export` — Export patients as CSV
- `GET /api/v1/metrics` — Aggregated health metrics
- `GET /api/v1/alerts` — Patients with threshold alerts (BMI, age)
- `GET /api/v1/alerts/counts` — Alert counts for dashboard
- `POST /api/v1/predict` — LSTM prediction (next values)
- `GET /api/v1/ml/status` — Model training status
- `POST /api/v1/ml/train` — Trigger LSTM training
- `POST /api/v1/load-data` — Load clinical CSV into MongoDB

## Features

- **Dashboard:** Stats (patients, LSTM status, alerts), metric cards, LSTM prediction widget
- **Patients:** List with search; patient detail modal; export to CSV; alerts view (BMI/age thresholds)
- **Predictions:** Dedicated page for LSTM prediction with help panel
- **Data & Model:** System status (MongoDB, model), load clinical data, trigger LSTM training
- **Alerts:** Configurable thresholds (e.g. BMI > 30, age > 80); alert counts on dashboard
- **UX:** Sidebar navigation, dark/light theme, skeleton loaders, empty and error states, responsive layout

## License

Datasets: VitalDB (PhysioNet, CC BY 4.0), UCI Heart (open). Code: MIT.
