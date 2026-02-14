#!/usr/bin/env python3
"""Build time-series CSV for LSTM from lab_data or synthetic vitals."""
import csv
import math
import random
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
OUT_TS = DATA_DIR / "ts_heart_rate.csv"


def synthetic_heart_rate(length: int = 3000):
    """Generate synthetic heart rate time series (bpm) without numpy."""
    values = []
    base = 72
    for i in range(length):
        t = i / 60.0
        trend = 0.02 * t
        seasonal = 8 * math.sin(2 * math.pi * t / 8.33) + 4 * math.sin(2 * math.pi * t / 3.33)
        noise = random.gauss(0, 2)
        v = base + trend + seasonal + noise
        values.append(max(50, min(120, v)))
    return values


def main():
    lab_path = DATA_DIR / "lab_data.csv"
    if lab_path.exists():
        try:
            import pandas as pd
            df = pd.read_csv(lab_path, nrows=50000)
            df.columns = df.columns.str.strip().str.lower()
            if "result" in df.columns:
                df["result"] = pd.to_numeric(df["result"], errors="coerce")
                df = df.dropna(subset=["result"])
                if len(df) >= 100:
                    col = "caseid" if "caseid" in df.columns else "case_id"
                    first = df[col].iloc[0]
                    series = df[df[col] == first]["result"].values
                    if len(series) < 100:
                        series = df["result"].values[:5000]
                    pd.DataFrame({"value": series}).to_csv(OUT_TS, index=False)
                    print(f"Wrote {OUT_TS} from lab_data ({len(series)} rows).")
                    return 0
        except ImportError:
            pass
    print("No lab_data.csv or too short; generating synthetic heart rate series.")
    values = synthetic_heart_rate()
    with open(OUT_TS, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["value"])
        for v in values:
            w.writerow([round(v, 4)])
    print(f"Wrote {OUT_TS} with {len(values)} rows.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
