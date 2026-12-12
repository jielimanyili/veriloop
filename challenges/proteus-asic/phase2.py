"""Phase 2: ISA + architecture bake-off (scaffolding).

The real bake-off logic is implemented in Phase 2, after the Phase 1.5 gate PR
merges. This entry point exists so the auto-trigger has something to run.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from loop_core.config import load_roster

HERE = Path(__file__).resolve().parent


def main() -> None:
    roster = load_roster()
    generators = [
        m["name"]
        for p in roster["providers"].values()
        for m in p["models"]
        if m.get("role") == "generator"
    ]
    spec = HERE / "SPEC.md"
    manifest = HERE / "manifest.yaml"
    print("Phase 2 — architecture bake-off (scaffolding).")
    print(f"  SPEC present: {spec.exists()}  |  manifest present: {manifest.exists()}")
    print(f"  generators: {generators}")
    # TODO(phase-2): dispatch architecture proposals to generators, run deterministic
    # feasibility checks, pick the winner (merge winner / reject rest), open human-gate PR.


if __name__ == "__main__":
    main()
