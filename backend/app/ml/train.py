"""Train LSTM on time-series data (synthetic or from lab_data)."""
import logging
import time
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader

from app.config import get_settings
from app.ml.lstm_model import LSTMPredictor

logger = logging.getLogger(__name__)


def _data_path(name: str) -> Path:
    from app.config import get_settings
    s = get_settings()
    if s.data_dir:
        return Path(s.data_dir) / name
    base = Path(__file__).resolve().parent.parent.parent.parent
    return base / "data" / name


def load_ts_data(limit_rows: Optional[int] = 10000) -> np.ndarray:
    """
    Load time-series data for LSTM. Prefer ts_heart_rate.csv (from prepare_ts_data).
    Fallback: synthetic sine + noise.
    """
    path = _data_path("ts_heart_rate.csv")
    if path.exists():
        df = pd.read_csv(path, nrows=limit_rows)
        col = "value" if "value" in df.columns else df.columns[-1]
        return df[col].ffill().values.astype(np.float32)
    # Synthetic: multiple sinusoids + trend + noise
    t = np.linspace(0, 100, 2000, dtype=np.float32)
    y = 70 + 10 * np.sin(t * 0.1) + 5 * np.sin(t * 0.3) + np.random.randn(2000).astype(np.float32) * 2
    return y


def train_lstm(
    seq_len: int = 24,
    output_steps: int = 6,
    hidden_size: int = 64,
    epochs: int = 20,
    batch_size: int = 32,
) -> float:
    """Train LSTM and save best checkpoint. Returns last loss."""
    data = load_ts_data()
    X, Y = [], []
    for i in range(len(data) - seq_len - output_steps):
        X.append(data[i : i + seq_len])
        Y.append(data[i + seq_len : i + seq_len + output_steps])
    X = np.array(X, dtype=np.float32).reshape(-1, seq_len, 1)
    Y = np.array(Y, dtype=np.float32)
    dataset = TensorDataset(torch.from_numpy(X), torch.from_numpy(Y))
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = LSTMPredictor(
        input_size=1,
        hidden_size=hidden_size,
        num_layers=2,
        output_steps=output_steps,
    ).to(device)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    criterion = nn.MSELoss()
    best_loss = float("inf")
    ckpt_dir = Path(__file__).resolve().parent / "checkpoints"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    for epoch in range(epochs):
        model.train()
        total = 0.0
        for xb, yb in loader:
            xb, yb = xb.to(device), yb.to(device)
            optimizer.zero_grad()
            out = model(xb)
            loss = criterion(out, yb)
            loss.backward()
            optimizer.step()
            total += loss.item()
        avg = total / len(loader)
        if avg < best_loss:
            best_loss = avg
            torch.save(model.state_dict(), ckpt_dir / "lstm_best.pt")
            torch.save(model.state_dict(), ckpt_dir / f"lstm_v{int(time.time())}.pt")
        if (epoch + 1) % 5 == 0:
            logger.info("Epoch %d loss=%.6f", epoch + 1, avg)
    return best_loss
