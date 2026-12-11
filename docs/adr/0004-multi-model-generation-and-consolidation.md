# ADR-0004: Multi-model generation and consolidation

- **Status:** accepted
- **Date:** 2026-12-11

## Context

We want diversity of candidate artifacts and objective comparison. A common mistake is
"model A does step 1, model B does step 2", which never compares anything on equal footing.

## Decision

For each artifact, dispatch **N ≥ 2 generator models in parallel** to produce candidates for
the *same* artifact; validate deterministically; score subjective qualities with a judge; then
the orchestrator selects or merges into a frozen reference.

- Generator roster (editable in `roster.yaml`): Claude Opus + Sonnet, DeepSeek chat + Reasoner.
- Judge: a separate strong model invocation.

## Consequences

- Same-artifact comparison is possible; model-per-step is avoided.
- Frozen references + stopping rules (beat-by-margin, 2 no-improvement passes) prevent thrash.
- Token cost is tracked per artifact as a cost→improvement ratio.
