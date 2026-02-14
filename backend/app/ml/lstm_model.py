"""LSTM model for time-series health metric prediction."""
import torch
import torch.nn as nn
from typing import Tuple


class LSTMPredictor(nn.Module):
    """LSTM that takes a sequence of scalar values and predicts next steps."""

    def __init__(
        self,
        input_size: int = 1,
        hidden_size: int = 64,
        num_layers: int = 2,
        dropout: float = 0.2,
        output_steps: int = 6,
    ):
        super().__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.output_steps = output_steps
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0,
        )
        self.fc = nn.Linear(hidden_size, output_steps)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (batch, seq_len, 1)
        out, _ = self.lstm(x)
        # use last time step
        last = out[:, -1, :]  # (batch, hidden_size)
        pred = self.fc(last)  # (batch, output_steps)
        return pred
