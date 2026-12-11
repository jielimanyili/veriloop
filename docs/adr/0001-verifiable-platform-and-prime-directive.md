# ADR-0001: Verifiable platform and the prime directive

- **Status:** accepted
- **Date:** 2026-12-11

## Context

We are building a problem-solving platform whose input is a challenge URL and whose output
is a validated solution, with minimum human intervention. The defining risk is that an
unsupervised agentic loop degenerates into an echo chamber: models grading their own output
and drifting into confidently-wrong conclusions.

## Decision

Adopt the prime directive as the governing rule:

> Every conclusion must trace to an external, non-LLM oracle. If a step has no oracle,
> it is a human gate — not a machine conclusion.

Concretely: **models propose; pinned, real tools verify; humans decide at gates.**

## Consequences

- The architecture is organized around the trust boundary between "oracle" and "opinion".
- Any step lacking an oracle must be routed to a human gate.
- The platform is described as *verifiable* rather than merely *autonomous*.
