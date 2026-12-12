# ADR-0007: Git branches + PRs as the model-output tracking surface

- **Status:** accepted
- **Date:** 2026-12-12

## Context

Model outputs were tracked as files committed directly to `main`, plus a JSONL trace log.
That gives raw I/O history but no diff-able, reviewable artifact history, and it pollutes
`main` with intermediate candidates.

## Decision

Track model outputs with Git branches and pull requests, using a **canonical output
path** so every candidate is a competing version of the *same* file:

- Each generator is prompted to emit the canonical file (e.g. `SPEC.md`, `isa.md`,
  `rtl/top.v`) on its own branch `phase-<N>-model-<name>`.
- Each opens a PR into `phase-<N>-dev` (label `model-candidate`). The orchestrator runs
  deterministic validators on each PR and comments the verdict + grounded feedback.
- Consolidation is a **deterministic pick**: the winning candidate's PR is **merged**
  into `phase-<N>-dev`; the losing PRs are **rejected and closed**. If no single
  candidate wins cleanly, a *consolidator-model* merges them — still a tracked model
  output, never a silent edit.
- One **pending** PR `phase-<N>-dev` → `main` (label `human-gate`) carries the winner.
  A human reviews, approves, and merges it — this IS the gate.
- `main` holds only ratified deliverables. The orchestrator never silently authors the
  canonical file: consolidation is either a pick (visible in PRs) or a model's merge.
- The orchestrator performs all git/PR operations (models produce text; only the Claude
  CLI could otherwise operate git, and DeepSeek cannot).

## Naming convention

Standard Git Flow / GitHub Flow uses `feature/`, `bugfix/`, `hotfix/`, `release/`,
`chore/`, `docs/`. We adapt because our primary axis is the phase:

- `phase-<N>-model-<name>` — one per generator (e.g. `phase-2-model-opus`)
- `phase-<N>-dev` — integration target; the winner is merged here, then PR'd to main

## Consequences

- Each model commit is tagged with its `trace_id`, linking the PR (artifact history) to
  `loop-log/traces.jsonl` (raw prompt/response/tokens).
- The human gate becomes a single, familiar PR review.
- Git history is the audit trail; the write-up can cite PRs as evidence of the loop.
