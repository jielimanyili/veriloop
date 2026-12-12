"""Summarize loop-log traces for progress tracking (counts + token spend)."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

from .config import ROOT


def summarize(log_dir: str | Path | None = None, step_prefix: str | None = None) -> dict:
    log_dir = Path(log_dir) if log_dir else ROOT / "loop-log"
    path = log_dir / "traces.jsonl"
    if not path.exists():
        return {"traces": 0, "by_step": {}, "by_model": {}, "tokens_in": 0, "tokens_out": 0}

    traces = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            t = json.loads(line)
            if step_prefix is None or (t.get("step") or "").startswith(step_prefix):
                traces.append(t)

    by_step: dict[str, int] = defaultdict(int)
    by_model: dict[str, dict] = defaultdict(
        lambda: {"calls": 0, "tokens_in": 0, "tokens_out": 0, "cost_usd": 0.0}
    )
    tin = tout = 0
    total_cost = 0.0
    for t in traces:
        by_step[t.get("step") or "(none)"] += 1
        m = by_model[f"{t.get('provider')}/{t.get('model')}"]
        m["calls"] += 1
        m["tokens_in"] += t.get("tokens_in") or 0
        m["tokens_out"] += t.get("tokens_out") or 0
        m["cost_usd"] += t.get("cost_usd") or 0.0
        tin += t.get("tokens_in") or 0
        tout += t.get("tokens_out") or 0
        total_cost += t.get("cost_usd") or 0.0

    return {
        "traces": len(traces),
        "by_step": dict(by_step),
        "by_model": {k: dict(v) for k, v in by_model.items()},
        "tokens_in": tin,
        "tokens_out": tout,
        "cost_usd": total_cost,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Summarize loop-log traces.")
    ap.add_argument("--json", action="store_true", help="emit machine-readable JSON")
    ap.add_argument("--step", default=None, help="only include traces whose step starts with this prefix")
    args = ap.parse_args()
    s = summarize(step_prefix=args.step)
    if args.json:
        print(json.dumps(s, indent=2))
        return
    print(f"traces: {s['traces']}   tokens: {s['tokens_in']} in / {s['tokens_out']} out   cost: ${s['cost_usd']:.4f}")
    print("by step:")
    for k, v in sorted(s["by_step"].items()):
        print(f"  {k}: {v}")
    print("by model:")
    for k, v in sorted(s["by_model"].items()):
        print(f"  {k}: {v['calls']} calls, {v['tokens_in']} in / {v['tokens_out']} out, ${v['cost_usd']:.4f}")


if __name__ == "__main__":
    main()
