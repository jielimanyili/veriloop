"""Auto-trigger: when a human-gate PR for phase N merges, run phase N+1.

Driven by .github/workflows/next-phase.yml. Reads the merged PR title, finds the
next phase in the registry (challenges/<name>/phases.yaml), and runs its script.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # veriloop root

from loop_core.config import ROOT

DEFAULT_REGISTRY = ROOT / "challenges" / "proteus-asic" / "phases.yaml"


def phase_from_title(title: str) -> str | None:
    m = re.search(r"\[phase-([0-9.]+)\]", title)
    return m.group(1) if m else None


def next_phase(current: str, registry: dict) -> dict | None:
    phases = registry["phases"]
    for i, p in enumerate(phases):
        if p["name"] == current and i + 1 < len(phases):
            return phases[i + 1]
    return None


def main() -> None:
    title = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("PR_TITLE", "")
    registry_path = Path(os.environ.get("PHASE_REGISTRY", DEFAULT_REGISTRY))
    registry = yaml.safe_load(registry_path.read_text(encoding="utf-8"))

    current = phase_from_title(title)
    if current is None:
        print(f"no phase tag in PR title {title!r}; nothing to trigger")
        return

    nxt = next_phase(current, registry)
    if nxt is None:
        print(f"phase {current} is the last phase; nothing to trigger")
        return

    if not nxt.get("script"):
        print(f"phase {nxt['name']} has no runner script; nothing to trigger")
        return

    script = ROOT / nxt["script"]
    print(f"merged phase {current} -> running phase {nxt['name']}: {script}")
    subprocess.run([sys.executable, str(script)], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
