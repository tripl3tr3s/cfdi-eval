"""Deterministic graders for the CFDI eval."""

from __future__ import annotations

import json
from pathlib import Path

REFERENCE_DIR = Path(__file__).resolve().parent.parent / "reference"


def load_reference(task: str) -> dict:
    return json.loads((REFERENCE_DIR / f"{task}.json").read_text(encoding="utf-8"))
