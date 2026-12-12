# ADR-0006: Dogfooding — solve instances through the platform's own loop

- **Status:** accepted
- **Date:** 2026-12-11

## Context

A subtle failure mode: the orchestrator (or a human) hand-writes a challenge's solution,
and that solution passing then proves the *orchestrator* works — not the *platform*. To
validate the platform's core claim, the platform must be used, not bypassed.

## Decision

For every challenge instance, candidate generation goes through the multi-model dispatch
loop, and correctness is settled by deterministic validators. The orchestrator's role is
confined to: prompting, consolidation/merging of validated candidates, running oracles, and
gate decisions. The orchestrator must not author the primary artifact directly.

## Consequences

- Proteus passing precheck becomes evidence *for the platform*, not just for a hand-built chip.
- Glue/consolidation is still hand-written (acceptable — it is not the primary artifact).
- Where the loop is impractical, the exception must be recorded and noted in the write-up.
