"""Health check with dependency status (MongoDB, model)."""
from typing import Literal
from app.services.database import get_db
from app.ml.inference import get_predictor


async def check_mongodb() -> Literal["up", "down"]:
    try:
        db = await get_db()
        await db.client.admin.command("ping")
        return "up"
    except Exception:
        return "down"


def check_model() -> Literal["loaded", "not_loaded"]:
    return "loaded" if get_predictor() is not None else "not_loaded"


async def full_health() -> dict:
    return {
        "status": "ok",
        "mongodb": await check_mongodb(),
        "model": check_model(),
    }
