# Phase 1.5 Design — Proof Infrastructure

Human-gate material: the mechanism design to ratify before Phase 2.

## Mutation-testing contract (Facet C)

- A **validator** maps an artifact to a verdict: **falsy = accept, truthy = reject**
  (e.g. `check_facts` returns the list of missing facts — empty = accept).
- A **mutation** is a deliberately-broken artifact.
- A validator is **trustworthy** (promoted to oracle) only if it:
  1. ACCEPTS all valid artifacts (no false negatives), and
  2. REJECTS all mutations (no false positives).
- Mutations are generated **deterministically** (e.g. remove one required fact) and,
  for *generated* validators, **adversarially** (a model produces subtle breaks).
- `mutation_test()` returns `trustworthy: bool` + the specific false positives/negatives.
  Untrustworthy validators are regenerated or discarded — never used to grade.

## Few-shot selection policy (Facet B)

- Winners are captured into `evals/records.jsonl` as
  `(prompt, candidate, verdict, judge_score)` tuples.
- The best artifacts are promoted to `fewshots/` as exemplars (with `.meta.json`).
- Exemplars are injected into future prompts at a `{fewshots}` placeholder.
- **Measurement:** token + cost per accepted artifact, before vs after injection,
  via `loop_core/stats.py --step <phase>`.

## Platform vs challenge split

- **Platform** (`loop_core/`): `mutation.py`, `evals.py`, `fewshots.py`, `stats.py` filter.
- **Challenge** (`challenges/proteus-asic/`): validator adapters (iverilog/verilator wrappers).

## Process note

Phase N starts when Phase N-1's `human-gate` PR is merged (this phase was triggered by
PR #17). Every phase ends with its own `human-gate` PR.

## Refinements from design review

A model critique (step `phase1.5-design-review`) surfaced these gaps; status noted:

- **False positive/negative labels were inverted** — FIXED in `mutation.py`. ("positive"
  = reject; false positive = valid wrongly rejected, false negative = mutation missed.)
- **Mutation-score threshold, not all-or-nothing** — adversarial mutations can be
  *equivalent mutants* (accidentally still valid). Strict 100% applies to deterministic
  mutations; generated validators use a score threshold + equivalent-mutant triage (Phase 2+).
- **Provenance** — eval records now carry `ts`, `validator_id`, `cost_usd`; exemplar
  `.meta.json` records the validator/version so poisoned records can be found.
- **Crash ≠ reject** — a crashing validator must surface as "error", never read as a
  mutation it "rejected" (Phase 3 simulator wrappers).
- **Measurement needs a control (A/B)** — before/after must use held-out prompts, same
  seeds, and pass-rate alongside cost; add exemplar diversity + eviction policy (Phase 2+).
- **Exit criteria / cost bounds** for regeneration loops (Phase 2+).

Open items not yet addressed: reward-hacking guard (exemplar selection by `judge_score`),
dedup/concurrency of the append-only eval log.

