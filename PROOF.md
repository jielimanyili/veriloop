# Proof Agenda — moving VeriLoop from 3.5 to 4.5+

An honest self-assessment rated the project **3.5/5**: right thesis, unproven generality,
moderate novelty. This document turns the three "move it to 4.5+" items into explicit,
measurable success criteria. It is a first-class deliverable: the project's real risk is
unproven claims, so proving them is the project.

## Facet A — Dogfooding: solve a hard problem *through* the platform

**Claim:** the platform, not the orchestrator, produces a working solution.

**Success criterion:** Proteus reaches a passing Tiny Tapeout precheck, where candidate
generation went through the multi-model loop and correctness was settled by deterministic
validators (see ADR-0006). Hand-authored glue is allowed; hand-authored primary artifacts
are not.

## Facet B — Measurement: prove iteration gets cheaper/better

**Claim:** the eval/fewshot library compounds; run N+1 is measurably cheaper or better than run N.

**Success criterion:** a recorded before/after metric showing lower tokens-per-accepted-artifact
and/or cost-per-accepted-artifact after injecting prior winners as few-shot examples.

**Mechanism:**
- `evals/` captures `(prompt → candidate → deterministic verdict → judge score)` tuples.
- `fewshots/` injects winning artifacts into later prompts.
- `loop_core/stats.py` + `cost_usd` provide the measurement.

## Facet C — A differentiated mechanism: mutation-tested validators

**Claim:** generated validators must prove they have teeth before grading anything.

The mechanism (from Phase 1.5): when the loop generates a validator, it also generates
mutations (known-bad artifacts) and requires the validator to reject them. A validator that
passes garbage is itself rejected. This is the project's best candidate for a genuinely
defensible contribution — applied to LLM-generated tooling, not just hand-written tests.

## Honest limits

- Facet C cannot be *forced* to be novel; mutation-testing the validator is our best real
  candidate and it is buildable, but "genuinely new" is a claim to be tested, not assumed.
- Facet B requires running extra iterations (real token/cost spend); the measurement budget
  is a governance decision.

## Status

- [ ] Facet A: Proteus to passing precheck (Phases 2–4, via the loop)
- [ ] Facet B: measurement infrastructure (Phase 1.5) + before/after metric (Phase 3)
- [ ] Facet C: mutation-testing mechanism implemented (Phase 1.5)
