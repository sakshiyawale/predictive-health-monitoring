#!/usr/bin/env python3
"""Download VitalDB clinical_data.csv and UCI heart.csv into data/."""
import sys
import urllib.request
from pathlib import Path

# Project root / data
DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

VITALDB_CLINICAL = "https://physionet.org/files/vitaldb/1.0.0/clinical_data.csv"
UCI_HEART = "https://raw.githubusercontent.com/murilommen/heart-disease-uci/master/heart.csv"


def download(url: str, dest: Path, desc: str) -> bool:
    print(f"Downloading {desc}...")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "PredictiveHealthMonitoring/1.0"})
        with urllib.request.urlopen(req, timeout=120) as r:
            with open(dest, "wb") as f:
                f.write(r.read())
        print(f"  -> {dest} ({dest.stat().st_size} bytes)")
        return True
    except Exception as e:
        print(f"  Error: {e}")
        return False


def main():
    ok1 = download(VITALDB_CLINICAL, DATA_DIR / "clinical_data.csv", "VitalDB clinical_data.csv")
    ok2 = download(UCI_HEART, DATA_DIR / "heart.csv", "UCI heart disease")
    if not ok1 and not ok2:
        print("No files downloaded. Check network or URLs.")
        sys.exit(1)
    print("Done.")


if __name__ == "__main__":
    main()
