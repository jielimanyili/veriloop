"""LLM-as-judge. Scores SUBJECTIVE qualities only.

Correctness is NEVER decided here — deterministic validators own that.
The judge produces rubric scores; the orchestrator combines judge score +
deterministic verdict into a final ranking.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RubricCriterion:
    key: str
    label: str
    description: str
    weight: float
    scale: tuple[int, int] = (1, 10)


DEFAULT_RUBRIC: list[RubricCriterion] = [
    RubricCriterion("novelty", "Novelty", "Proposes something genuinely new / differentiated.", 0.30),
    RubricCriterion("clarity", "Clarity", "Clear, precise, readable.", 0.25),
    RubricCriterion("extensibility", "Extensibility", "Generalizes and extends to unseen cases.", 0.25),
    RubricCriterion("reasoning", "Reasoning", "Reasoning is sound (NOT code correctness).", 0.20),
]


def build_judge_prompt(task: str, artifact: str, rubric=None) -> str:
    """Build a judge prompt requesting structured rubric scores.

    The judge returns JSON scores + a short rationale, NEVER a correctness
    verdict. Full orchestration lands in Phase 2 (architecture bake-off).
    """
    rubric = rubric or DEFAULT_RUBRIC
    criteria = "\n".join(
        f"- {c.label} ({c.key}, scale {c.scale[0]}-{c.scale[1]}): {c.description}"
        for c in rubric
    )
    return (
        "You are scoring an artifact for the following task.\n\n"
        f"TASK:\n{task}\n\n"
        f"ARTIFACT:\n{artifact}\n\n"
        "Score ONLY these subjective qualities (correctness is handled by tools, not you):\n"
        f"{criteria}\n\n"
        'Return a JSON object: {"scores": {"<key>": <int>}, "rationale": "..."}'
    )
