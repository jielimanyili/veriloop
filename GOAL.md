# VeriLoop — Goal & Prime Directive

> **Status: FROZEN (signed off 2026-12-11).** Change only by explicit re-agreement.

## Goal

A **self-directed, verifiable problem-solving platform**. Input: a challenge URL.
The platform autonomously:

1. **Parses requirements** from the challenge.
2. **Assembles the required domain knowledge** and pins real verification tools.
3. **Plans** a solution.
4. **Executes** the plan.
5. **Validates** against external ground truth.
6. **Iterates** to convergence.

…with humans only at *decision gates*, and every conclusion traceable to a
non-LLM oracle.

## Prime Directive

> **Every conclusion must trace to an external, non-LLM oracle.**
> **If a step has no oracle, it is a human gate — not a machine conclusion.**

## The pipeline

```
challenge URL
   ▼
[1] Parse requirements ─────────▶ SPEC (frozen)
[2] Assemble knowledge + tools ─▶ Knowledge Pack (frozen)
[3] Plan ───────────────────────▶ Architecture (frozen)
[4] Execute ────────────────────▶ Implementation
[5] Validate (deterministic) ───▶ pass/fail + metrics
[6] Revise (gated loop) ────────▶ converge on reference
```

## Roles

- **Models propose** (generators).
- **Tools verify** (deterministic validators — never an LLM).
- **Humans decide** at gates where no oracle exists.

## Two deliverables

1. **The platform** (`loop_core/` + orchestration) — reusable, challenge-agnostic.
2. **Proteus ASIC** (`challenges/proteus-asic/`) — first proof-of-concept instance.
