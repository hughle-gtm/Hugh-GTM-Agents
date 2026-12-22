"""Load config (TOML) and data (CSV). Point GTM_DATA_DIR / GTM_CONFIG_DIR at your own copies."""
from __future__ import annotations

import csv
import json
import os
import tomllib
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(os.environ.get("GTM_DATA_DIR", ROOT / "data" / "sample"))
CONFIG = Path(os.environ.get("GTM_CONFIG_DIR", ROOT / "config"))
OUT = Path(os.environ.get("GTM_OUT_DIR", ROOT / "out"))


def config(name: str) -> dict:
    with open(CONFIG / f"{name}.toml", "rb") as f:
        return tomllib.load(f)


def rows(name: str) -> list[dict]:
    with open(DATA / f"{name}.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_json(name: str):
    return json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))


def day(value: str) -> date:
    return datetime.fromisoformat(value).date()


def as_of() -> date:
    """The 'today' every calculation uses. Set GTM_AS_OF for real data; defaults to the sample date."""
    return day(os.environ.get("GTM_AS_OF", config("business")["sample_as_of"]))


def write_csv(name: str, records: list[dict]) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        if records:
            writer = csv.DictWriter(f, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    return path
