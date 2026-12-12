# VeriLoop

A **verifiable problem-solving platform**. Point it at a challenge URL; it parses
requirements, assembles domain knowledge + real verification tools, plans,
executes, validates against external ground truth, and iterates — with humans
only at decision gates.

See [GOAL.md](GOAL.md) for the frozen goal and the **prime directive**,
[ARCHITECTURE.md](ARCHITECTURE.md) for the platform design (ADRs in [docs/adr/](docs/adr/)),
and [PROOF.md](PROOF.md) for the proof agenda (success criteria that move the project from
3.5 to 4.5+).

## Structure

```
veriloop/
├── GOAL.md              # frozen goal + prime directive
├── roster.yaml          # editable model roster (no code changes needed)
├── loop_core/           # the platform engine (challenge-agnostic Python package)
│   ├── config.py        # .env + roster.yaml loading
│   ├── dispatch.py      # uniform dispatch to all roster models + trace logging
│   ├── log.py           # append-only JSONL trace logger
│   ├── judge.py         # LLM-as-judge (subjective qualities only)
│   └── validate.py      # deterministic validator registry (correctness oracle)
├── evals/               # permanent benchmark store (committed)
├── fewshots/            # compounding exemplar library (committed)
├── loop-log/            # raw interaction traces (gitignored)
└── challenges/
    └── proteus-asic/    # first proof-of-concept instance
```

## Quickstart

```bash
cd veriloop    # or wherever you cloned the repo
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env        # then fill in keys

# list the roster
.venv/bin/python -m loop_core.dispatch --list

# dispatch a prompt to a model
.venv/bin/python -m loop_core.dispatch --model sonnet --prompt "hi"
```

## Model roster (editable in `roster.yaml`)

| Provider | Models | Role |
|---|---|---|
| Anthropic (via `claude` CLI) | opus, sonnet | generator |
| Anthropic | judge-opus | judge |
| DeepSeek (OpenAI-compatible) | deepseek-chat, deepseek-reasoner | generator |

## Status

- [x] **Phase 0** — scaffold + dispatch harness + trace logging (in progress)
- [ ] Phase 1 — requirements extraction (SPEC)
- [ ] Phase 2 — ISA + architecture bake-off
- [ ] Phase 3 — RTL + assembler + firmware
- [ ] Phase 4 — verification + Tiny Tapeout flow + write-up
