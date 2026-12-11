"""Orchestration helpers: parallel multi-model generation + judging."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Optional

from .dispatch import DispatchResult, dispatch


def generate(
    prompt: str,
    models: list[str],
    step: str,
    system: Optional[str] = None,
    max_workers: int = 4,
) -> dict[str, DispatchResult]:
    """Dispatch `prompt` to each model in parallel. Returns {model: result}.

    A failing model yields a DispatchResult whose text starts with 'ERROR:'.
    """

    def _call(m: str) -> tuple[str, DispatchResult]:
        try:
            return m, dispatch(prompt, m, step=step, system=system)
        except Exception as e:  # noqa: BLE001
            return m, DispatchResult(
                provider="error",
                model=m,
                role="generator",
                text=f"ERROR: {type(e).__name__}: {e}",
            )

    results: dict[str, DispatchResult] = {}
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futs = [ex.submit(_call, m) for m in models]
        for fut in as_completed(futs):
            m, res = fut.result()
            results[m] = res
    return results
