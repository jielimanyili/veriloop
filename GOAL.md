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
[1] Parse requirements + partition deliverables ─▶ SPEC + manifest (frozen)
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

## Deliverable and proof-of-concept

**The deliverable is the platform itself** — `loop_core/` plus the process
(snapshot → extract → partition → plan → execute → validate → revise, with human gates).
**Challenges are proof-of-concept instances** that exercise and validate the platform,
not ends in themselves. Proteus ASIC (`challenges/proteus-asic/`) is the first such PoC.
