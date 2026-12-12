# Progress Tracker

Canonical, version-controlled progress for **VeriLoop**. Updated at each phase/gate.
See [GOAL.md](GOAL.md) (goal), [ARCHITECTURE.md](ARCHITECTURE.md) (design),
[docs/adr/](docs/adr/) (decisions).

Legend: `[ ]` not started · `[~]` in progress · `[x]` done · `[!]` blocked

## Phases

- [x] **Phase 0** — scaffold + dispatch harness + trace logging (`fb12928`)
- [x] **Phase 1** — requirements extraction + deliverable partition → [`SPEC.md`](challenges/proteus-asic/SPEC.md) + `manifest.yaml`
- [ ] **Phase 1.5** — self-provisioning (knowledge pack + validator meta-validation)
- [ ] **Phase 2** — ISA + architecture bake-off
- [ ] **Phase 3** — RTL + assembler + firmware
- [ ] **Phase 4** — verification + Tiny Tapeout flow + write-up

## Gates (human decision points)

| Gate | Phase | Status |
|---|---|---|
| Post-spec | 1 | ⏳ **AWAITING sign-off** — review [`SPEC.md`](challenges/proteus-asic/SPEC.md) + `manifest.yaml` |
| Post-architecture | 2 | not reached |
| Pre-submit / pre-spend | 4 | not reached |

## Current focus

Parked at the **post-spec gate**. Next action: sign off on SPEC.md + manifest.yaml → start Phase 2.

## Metrics

Refresh with: `.venv/bin/python -m loop_core.stats`

| Metric | Value (Phase 0–1) |
|---|---|
| Model calls logged | 9 (`loop-log/traces.jsonl`) |
| Tokens in / out | 9,102 / 24,650 |
| Cost | not yet tracked (added after Phase 1) |

> ⚠️ **Historical note:** Claude input tokens were **undercounted** in Phase 1 — the CLI
> reported only uncached tokens (`input_tokens: 2`) instead of the real total (~16K/call,
> including the CLI's ~12K system prompt). Fixed in `loop_core/dispatch.py`; `cost_usd`
> tracking starts after this point.

## Deliverables

- **Phase 0** — `loop_core/` (config, dispatch, orchestrate, log, judge, validate, fetch,
  stats), `roster.yaml`, `ARCHITECTURE.md`, `docs/adr/` (0001–0005).
- **Phase 1** — `challenges/proteus-asic/SPEC.md` + `manifest.yaml`, `snapshot/` (challenge.html + .md +
  provenance.json), `facts.txt`, `artifacts/phase1-candidates/` (4 extractions + judge),
  `artifacts/phase1-manifests/` (4 partitions).
