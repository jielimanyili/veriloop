# ADR-0003: Human gates at phase boundaries

- **Status:** accepted
- **Date:** 2026-12-11

## Context

"Minimum human in the loop" is the goal, but "zero human" is unsafe: some judgments
(novelty, overall quality, spend decisions) have no oracle and must not be delegated to
a model.

## Decision

Structure the pipeline so the human's role is to **decide at checkpoints**, not to do the
work between them. Gates:

1. **Post-spec** — approve the frozen requirements spec.
2. **Post-architecture** — approve the chosen design before implementation.
3. **Pre-submit / pre-spend** — approve irreversible actions (tapeout, publish, submit).

## Consequences

- Gates are a feature (the human is the final subjective judge), not a bug.
- The machine does everything between gates.
- Cost/governance (budgets, keys, stop conditions) stays with the human.
