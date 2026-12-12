"""Few-shot library: promote winning artifacts to exemplars and inject them into prompts.

Compounding exemplar store (Facet B): the best artifacts per step are saved and
injected as few-shot examples into future prompts, so the loop gets cheaper/better
with every run.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Optional

from .config import ROOT

FEWSHOTS_DIR = ROOT / "fewshots"


def save_exemplar(name: str, content: str, meta: Optional[dict] = None,
                  out_dir: str | Path | None = None) -> Path:
    d = Path(out_dir) if out_dir else FEWSHOTS_DIR
    d.mkdir(parents=True, exist_ok=True)
    path = d / name
    path.write_text(content, encoding="utf-8")
    (d / f"{name}.meta.json").write_text(json.dumps(meta or {}, indent=2), encoding="utf-8")
    return path


def list_exemplars(out_dir: str | Path | None = None) -> list[str]:
    d = Path(out_dir) if out_dir else FEWSHOTS_DIR
    return sorted(p.name for p in d.glob("*.md") if not p.name.endswith(".meta.json"))


def inject_exemplars(template: str, names: list[str], out_dir: str | Path | None = None,
                     placeholder: str = "{fewshots}") -> str:
    """Inject exemplar contents into `template` at `placeholder`."""
    d = Path(out_dir) if out_dir else FEWSHOTS_DIR
    blocks = []
    for n in names:
        content = (d / n).read_text(encoding="utf-8")
        blocks.append(f"### Exemplar: {n}\n{content}")
    return template.replace(placeholder, "\n\n".join(blocks))
