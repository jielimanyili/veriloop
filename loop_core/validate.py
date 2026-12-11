"""Deterministic validators — the ONLY source of truth for correctness.

Validators are challenge-domain adapters. For ASIC they wrap iverilog/verilator/
yosys + the Tiny Tapeout flow; for other domains they wrap pytest/cargo/go test.

A validator must NEVER be an LLM's opinion. Generated validators must pass
mutation-testing before they are promoted to oracle status.
"""
from __future__ import annotations

from typing import Any, Callable


def check_facts(text: str, facts: list[str]) -> list[str]:
    """Return the facts (case-insensitive substrings) missing from `text`.

    Deterministic oracle for requirement-extraction completeness. LLM judges are
    NOT used for this — see the prime directive. (An LLM judge was observed to
    hallucinate "all candidates are identical" in Phase 1; this check refuted it.)
    """
    low = text.lower()
    return [f for f in facts if f.lower() not in low]


_VALIDATORS: dict[str, Callable] = {}


def register(name: str) -> Callable:
    def deco(fn: Callable) -> Callable:
        _VALIDATORS[name] = fn
        return fn

    return deco


def run(name: str, ctx: dict[str, Any] | None = None, **kw) -> Any:
    """Run a registered validator. Raises KeyError if unknown."""
    if name not in _VALIDATORS:
        raise KeyError(f"unknown validator {name!r}; registered: {sorted(_VALIDATORS)}")
    return _VALIDATORS[name](ctx or {}, **kw)


def registered() -> list[str]:
    return sorted(_VALIDATORS)



def register(name: str) -> Callable:
    def deco(fn: Callable) -> Callable:
        _VALIDATORS[name] = fn
        return fn

    return deco


def run(name: str, ctx: dict[str, Any] | None = None, **kw) -> Any:
    """Run a registered validator. Raises KeyError if unknown."""
    if name not in _VALIDATORS:
        raise KeyError(f"unknown validator {name!r}; registered: {sorted(_VALIDATORS)}")
    return _VALIDATORS[name](ctx or {}, **kw)


def registered() -> list[str]:
    return sorted(_VALIDATORS)
