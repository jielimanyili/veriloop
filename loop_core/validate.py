"""Deterministic validators — the ONLY source of truth for correctness.

Validators are challenge-domain adapters. For ASIC they wrap iverilog/verilator/
yosys + the Tiny Tapeout flow; for other domains they wrap pytest/cargo/go test.

A validator must NEVER be an LLM's opinion. Generated validators must pass
mutation-testing before they are promoted to oracle status.
"""
from __future__ import annotations

from typing import Any, Callable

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
