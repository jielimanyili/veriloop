# ADR-0002: Deterministic oracles over LLM judges

- **Status:** accepted
- **Date:** 2026-12-11

## Context

LLM-as-judge is cheap and convenient but unreliable for correctness. In the first
requirements-extraction run, the judge claimed four distinct candidates were "identical
character-for-character" and diagnosed a phantom pipeline bug, then scored all four equally.
A deterministic check (md5 hashes + a 32-fact coverage grep) refuted the claim and produced
a real, actionable ranking: `deepseek-reasoner` most complete (33/33), `sonnet` missing the
supply voltages, `deepseek-chat` missing the KLayout fact.

## Decision

- Deterministic validators are the primary (and only) correctness oracle.
- LLM-as-judge is restricted to subjective qualities (novelty, clarity, extensibility,
  reasoning) on a fixed rubric, and is never a correctness verdict.
- `check_facts()` in `loop_core/validate.py` is the canonical deterministic oracle for
  requirement-extraction completeness.

## Consequences

- Trust in ranking derives from tooling, not opinion.
- Judge prompts must never request correctness verdicts.
- Subjective scoring remains useful for architecture/write-up phases where no oracle exists.
