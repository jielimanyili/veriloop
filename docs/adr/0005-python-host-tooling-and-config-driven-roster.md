# ADR-0005: Python host tooling and config-driven roster

- **Status:** accepted
- **Date:** 2026-12-11

## Context

The deliverable spans RTL (Verilog — fixed by the Tiny Tapeout IHP template), firmware in the
chip's own ISA, and host tooling (assembler, dispatch harness, validators). We needed to choose
a language for the host tooling and how to configure models.

## Decision

- **Host tooling in Python**: the Tiny Tapeout/cocotb ecosystem is Python; fastest iteration;
  the `openai` SDK and the `claude` CLI cover both provider types.
- **RTL stays Verilog/SystemVerilog** (non-negotiable: the TT template is Verilog).
- **Config-driven roster** (`roster.yaml`) so models can be added/removed without code changes,
  enabling the later "score-and-prune the roster" step.

## Consequences

- `loop_core` is an importable Python package (underscore, not hyphen).
- Provider credentials live in a gitignored `.env`; `roster.yaml` is committed.
- Adding a model/provider is a YAML edit, not a code change.
