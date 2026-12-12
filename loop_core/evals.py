"""Eval store: capture benchmark tuples (prompt -> candidate -> verdict -> score).

These tuples are the permanent benchmark used to score models across runs and
future model versions (Facet B of the proof agenda).
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Optional

from .config import ROOT

EVALS_DIR = ROOT / "evals"


def record_eval(prompt: str, candidate: str, verdict: Any, judge_score: Any,
                step: str, model: Optional[str] = None,
                validator_id: Optional[str] = None, cost_usd: Optional[float] = None,
                out_dir: str | Path | None = None) -> dict:
    """Append an eval record as JSONL and return it."""
    d = Path(out_dir) if out_dir else EVALS_DIR
    d.mkdir(parents=True, exist_ok=True)
    record = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "step": step,
        "model": model,
        "validator_id": validator_id,   # which validator/version produced the verdict
        "cost_usd": cost_usd,
        "prompt": prompt,
        "candidate": candidate,
        "verdict": verdict,           # deterministic verdict (pass/fail, fact coverage, …)
        "judge_score": judge_score,   # subjective score (may be None)
    }
    with open(d / "records.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record


def load_evals(out_dir: str | Path | None = None) -> list[dict]:
    d = Path(out_dir) if out_dir else EVALS_DIR
    path = d / "records.jsonl"
    if not path.exists():
        return []
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out
