"""MongoDB connection and initialization."""
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from app.config import get_settings


_client: AsyncIOMotorClient | None = None
_db: AsyncIOMotorDatabase | None = None


async def get_db() -> AsyncIOMotorDatabase:
    """Return MongoDB database instance."""
    global _db
    if _db is None:
        await init_db()
    return _db


async def init_db() -> None:
    """Create MongoDB client and DB. Create indexes if needed."""
    global _client, _db
    s = get_settings()
    _client = AsyncIOMotorClient(s.mongodb_uri, serverSelectionTimeoutMS=5000)
    _db = _client[s.mongodb_db]
    try:
        await _client.admin.command("ping")
        await _db.patients.create_index("case_id", unique=True)
        await _db.metrics.create_index([("case_id", 1), ("name", 1), ("dt", 1)])
    except Exception:
        pass  # indexes created on first use; allow app to start without MongoDB
