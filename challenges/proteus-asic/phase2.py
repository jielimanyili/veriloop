"""Phase 2: ISA + architecture bake-off.

Dispatches architecture proposals to generator models, runs deterministic
feasibility checks, picks the winner, and drives the branch/PR flow
(merge winner / reject rest) ending in a human-gate PR.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from loop_core.config import ROOT, list_models, load_roster
from loop_core.gitflow import GitFlow
from loop_core.orchestrate import generate

HERE = Path(__file__).resolve().parent
CANONICAL = "challenges/proteus-asic/ARCHITECTURE.md"

ARCH_PROMPT = """You are designing a general-purpose, reprogrammable protocol emulator ASIC.

Constraints (from the frozen spec):
- IHP 130nm CMOS5L, 8x4 tiles = 32 tiles, ~32K logic cells, ~1.0 mm².
- 24 digital pins (8 in, 8 out, 8 bidirectional) + clock + reset.
- 60 MHz clock. Flops don't start at 0; use rst_n.
- Reprogrammable after fabrication (flexibility is the main judging criterion).
- Baseline: UART, SPI (modes 0-3), I2C (100/400 kHz). Stretch: USB LS, 10BASE-T, JTAG, SWD, PS/2, CAN.
- Inspiration: RP2040 PIO, TI PRU.

Produce an ARCHITECTURE spec with these sections in this order:
1. Overview (block list)
2. Instruction set (full ISA: every instruction with its fields and encoding)
3. Microarchitecture (state machines, register file, FIFOs, instruction memory)
4. Pin mapping (how SMs map to pins; side-set; pull-ups)
5. Host interface (how the program loads)
6. Timing (delay cycles, dividers, worst-case path)
7. Resource estimate (cell breakdown)
8. Clock & reset

FIRST output a machine-checkable summary block EXACTLY in this format (one key per
line, then a blank line before the prose):

encoding_width: <instruction word bits, must be <=32>
sm_count: <number of state machines>
fifo_depth: <words per FIFO>
instr_mem_words: <instruction memory depth>
cell_estimate: <total logic cells, must be <=32000>
target_mhz: <target clock, must be >=60>

Be specific and self-consistent with numbers. The design is deterministically checked
for encoding width (<=32), area budget (<=32000 cells), and clock (>=60 MHz).

SPEC:
{spec}
"""


def _grab(text: str, key: str) -> int | None:
    m = re.search(rf"^{key}:\s*(\d+)", text, re.MULTILINE)
    return int(m.group(1)) if m else None


def run_checks(text: str) -> dict:
    checks: dict = {}
    w = _grab(text, "encoding_width")
    checks["encoding<=32"] = (w is not None and w <= 32, f"encoding_width={w}")
    c = _grab(text, "cell_estimate")
    checks["budget<=32000"] = (c is not None and c <= 32000, f"cell_estimate={c}")
    mhz = _grab(text, "target_mhz")
    checks["clock>=60"] = (mhz is not None and mhz >= 60, f"target_mhz={mhz}")
    terms = ["instruction set", "state machine", "pin mapping", "host interface", "timing", "reset"]
    missing = [t for t in terms if t not in text.lower()]
    checks["complete"] = (not missing, f"missing={missing}" if missing else "complete")
    checks["score"] = sum(
        1 for k in ("encoding<=32", "budget<=32000", "clock>=60", "complete") if checks[k][0]
    )
    return checks


def main() -> None:
    roster = load_roster()
    generators = [m["name"] for _, m in list_models(roster, "generator")]

    spec = (HERE / "SPEC.md").read_text(encoding="utf-8")
    prompt = ARCH_PROMPT.format(spec=spec)

    print("=== 1. generate architecture candidates (parallel) ===")
    results = generate(prompt, generators, step="phase2-arch")

    print("=== 2. deterministic feasibility checks ===")
    scores: dict[str, dict] = {}
    for name in sorted(results):
        checks = run_checks(results[name].text)
        scores[name] = checks
        parts = ", ".join(f"{k}={v[1]}" for k, v in checks.items() if k != "score")
        print(f"{name}: score={checks['score']}/4 | {parts}")

    winner = max(scores, key=lambda n: scores[n]["score"])
    print(f"=== WINNER: {winner} (score {scores[winner]['score']}/4) ===")

    print("=== 3. branch/PR flow (merge winner, reject rest) ===")
    gf = GitFlow(ROOT)
    phase = 2
    dev = gf.dev_branch(phase)
    gf.checkout(gf.base)
    if gf.git("branch", "--list", dev) == "":
        gf.git("checkout", "-b", dev)
        gf.git("push", "-u", gf.remote, dev)
    gf.checkout(gf.base)

    pr_numbers: dict[str, str] = {}
    for name in sorted(results):
        url = gf.stage_candidate(
            phase,
            name,
            {CANONICAL: results[name].text},
            f"[phase-2] {name}: architecture candidate (score {scores[name]['score']}/4)",
        )
        pr_numbers[name] = url.split("/")[-1]
        print(f"{name}: PR {url}")

    gf.gh("pr", "merge", pr_numbers[winner], "--merge")
    print(f"merged winner PR {pr_numbers[winner]} ({winner})")
    for name in pr_numbers:
        if name != winner:
            gf.gh("pr", "close", pr_numbers[name], "--comment",
                  f"Rejected: {winner} won (score {scores[winner]['score']}/4).")
            print(f"closed {name} PR {pr_numbers[name]}")

    gate = gf.pr_create(
        title="[phase-2] architecture + ISA (human gate)",
        body=f"Winner: {winner} (deterministic score {scores[winner]['score']}/4). "
             f"Review and merge to ratify Phase 2.",
        base=gf.base, head=dev, label="human-gate",
    )
    print(f"=== gate PR: {gate} ===")


if __name__ == "__main__":
    main()

