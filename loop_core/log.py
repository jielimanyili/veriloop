"""Trace logging: records every model interaction to loop-log/traces.jsonl."""
from __future__ import annotations

import json
import threading
import time
import uuid
from pathlib import Path

from .config import ROOT

_WRITE_LOCK = threading.Lock()


class TraceLogger:
    """Append-only JSONL logger. One line per interaction. Thread-safe."""

    def __init__(self, log_dir: str | Path | None = None) -> None:
        self.log_dir = Path(log_dir) if log_dir else ROOT / "loop-log"
        self.log_dir.mkdir(parents=True, exist_ok=True)

    def log(self, **fields) -> str:
        record = {
            "trace_id": str(uuid.uuid4()),
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            **fields,
        }
        line = json.dumps(record, ensure_ascii=False) + "\n"
        with _WRITE_LOCK:
            with open(self.log_dir / "traces.jsonl", "a", encoding="utf-8") as f:
                f.write(line)
        return record["trace_id"]
