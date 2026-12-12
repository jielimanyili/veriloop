# ADR-0007: Git branches + PRs as the model-output tracking surface

- **Status:** accepted
- **Date:** 2026-12-12

## Context

Model outputs were tracked as files committed directly to `main`, plus a JSONL trace log.
That gives raw I/O history but no diff-able, reviewable artifact history, and it pollutes
`main` with intermediate candidates.

## Decision

Track model outputs with Git branches and pull requests:

- Each generator's candidate lives on `phase-<N>-model-<name>`, opened as a PR into
  `phase-<N>-dev` (label `model-candidate`). The orchestrator runs deterministic
  validators on the PR, comments the verdict + grounded feedback, and drives revisions
  as new commits.
- The chosen result lives on `phase-<N>-consolidated`, opened as a single PR into `main`
  (label `human-gate`). A human reviews, approves, and merges it — this IS the gate.
- `main` holds only ratified deliverables; candidate artifacts are never committed there.
  Glue (challenge scaffolding, planning docs) goes straight to `main`; only *primary
  artifacts* go through branches + the consolidated PR.
- The orchestrator performs all git/PR operations (models produce text; only the Claude
  CLI could otherwise operate git, and DeepSeek cannot).

## Naming convention

Standard Git Flow / GitHub Flow uses `feature/`, `bugfix/`, `hotfix/`, `release/`,
`chore/`, `docs/`. We adapt because our primary axis is the phase:

- `phase-<N>-model-<name>` — one per generator (e.g. `phase-2-model-opus`)
- `phase-<N>-dev` — integration target for model PRs
- `phase-<N>-consolidated` — orchestrator's chosen result, the human-gate PR to main

## Consequences

- Each model commit is tagged with its `trace_id`, linking the PR (artifact history) to
  `loop-log/traces.jsonl` (raw prompt/response/tokens).
- The human gate becomes a single, familiar PR review.
- Git history is the audit trail; the write-up can cite PRs as evidence of the loop.
