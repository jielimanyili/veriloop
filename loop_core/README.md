# loop_core — the platform engine

Challenge-agnostic orchestration. See `../GOAL.md` for the goal + prime directive.

## Modules

- `config.py` — loads `.env` + `roster.yaml`.
- `dispatch.py` — uniform dispatch to all roster models (CLI + OpenAI-compat), with trace logging.
- `log.py` — append-only JSONL trace logger (`../loop-log/traces.jsonl`).
- `judge.py` — LLM-as-judge for SUBJECTIVE qualities only.
- `validate.py` — deterministic validator registry (the correctness oracle).

## Usage

```bash
.venv/bin/python -m loop_core.dispatch --list
.venv/bin/python -m loop_core.dispatch --model sonnet --prompt "hello"
```
