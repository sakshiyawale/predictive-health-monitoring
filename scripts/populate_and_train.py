#!/usr/bin/env python3
"""
Populate MongoDB with clinical data and train the LSTM model.
Run from project root: PYTHONPATH=backend python3 scripts/populate_and_train.py
Requires: MongoDB running (e.g. docker run -d -p 27017:27017 mongo:7)
"""
import asyncio
import os
import sys
from pathlib import Path

# Ensure backend is on path when run from project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND = PROJECT_ROOT / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))
os.chdir(PROJECT_ROOT)


async def load_data(limit: int = 2000):
    from app.services.database import init_db
    from app.services.dataset import load_clinical_into_mongo

    print("Connecting to MongoDB...")
    await init_db()
    print(f"Loading clinical data (limit={limit})...")
    n = await load_clinical_into_mongo(limit=limit)
    print(f"Loaded {n} patients into MongoDB.")
    return n


def train_model():
    from app.ml.train import train_lstm
    from app.config import get_settings

    s = get_settings()
    print("Training LSTM model...")
    train_lstm(
        seq_len=s.lstm_seq_len,
        output_steps=min(6, s.lstm_seq_len),
        hidden_size=s.lstm_hidden,
        epochs=s.lstm_epochs,
    )
    print("Training complete. Checkpoint saved to backend/app/ml/checkpoints/lstm_best.pt")


def main():
    limit = 2000
    if len(sys.argv) > 1:
        try:
            limit = int(sys.argv[1])
        except ValueError:
            pass

    # 1. Populate database
    try:
        n = asyncio.run(load_data(limit=limit))
    except Exception as e:
        print(f"Failed to load data: {e}", file=sys.stderr)
        print("Ensure MongoDB is running: docker run -d -p 27017:27017 mongo:7", file=sys.stderr)
        sys.exit(1)

    # 2. Train model
    try:
        train_model()
    except Exception as e:
        print(f"Training failed: {e}", file=sys.stderr)
        sys.exit(1)

    print("Done. Database populated and model trained.")


if __name__ == "__main__":
    main()
