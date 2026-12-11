"""Configuration loading for VeriLoop.

Loads:
  - `.env`        -> provider credentials / base URLs (gitignored)
  - `roster.yaml` -> the editable model roster
"""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent


def load_env() -> None:
    """Load `.env` from the repo root into the process environment."""
    load_dotenv(ROOT / ".env", override=False)


def load_roster(path: str | Path | None = None) -> dict[str, Any]:
    load_env()
    p = Path(path) if path else ROOT / "roster.yaml"
    with open(p, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def find_model(roster: dict[str, Any], ref: str) -> tuple[str, dict[str, Any]]:
    """Resolve a model ref: 'opus', 'deepseek-chat', or 'anthropic/opus'."""
    providers = roster["providers"]
    if "/" in ref:
        prov, name = ref.split("/", 1)
        for m in providers[prov]["models"]:
            if m["name"] == name:
                return prov, m
        raise KeyError(f"model {ref!r} not found")
    for prov, pconf in providers.items():
        for m in pconf["models"]:
            if m["name"] == ref:
                return prov, m
    raise KeyError(f"model {ref!r} not found")


def list_models(roster: dict[str, Any], role: str | None = None) -> list[tuple[str, dict[str, Any]]]:
    out = []
    for prov, pconf in roster["providers"].items():
        for m in pconf["models"]:
            if role is None or m.get("role") == role:
                out.append((prov, m))
    return out
