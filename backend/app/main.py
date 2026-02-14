"""FastAPI application entrypoint."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.services.database import init_db
from app.api.health import router as health_router
from app.api.patients import router as patients_router
from app.api.predict import router as predict_router
from app.api.ml import router as ml_router
from app.api.load_data import router as load_data_router
from app.api.alerts import router as alerts_router
from app.api.vitals import router as vitals_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    # shutdown if needed


app = FastAPI(
    title=get_settings().app_name,
    description="Health monitoring API with LSTM predictions",
    version="1.0.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(health_router)
app.include_router(patients_router)
app.include_router(predict_router)
app.include_router(ml_router)
app.include_router(load_data_router)
app.include_router(alerts_router)
app.include_router(vitals_router)


@app.get("/")
async def root():
    return {"service": "Predictive Health Monitoring API", "docs": "/docs"}
