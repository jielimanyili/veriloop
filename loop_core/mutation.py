"""Mutation-testing: prove a validator has teeth.

A validator is "trustworthy" only if it ACCEPTS valid artifacts and REJECTS
mutations (known-bad artifacts). Generated validators must pass this before
they are promoted to oracle status (Facet C of the proof agenda, PROOF.md).

Convention: `validator(artifact)` returns a TRUTHY value to reject, a FALSY
value to accept. E.g. `check_facts` returns the list of missing facts — empty
list = accept, non-empty = reject.
"""
from __future__ import annotations

import re
from typing import Callable

Validator = Callable[[str], object]


def mutation_test(validator: Validator, valid_artifacts: list[str],
                  mutations: list[str]) -> dict:
    """Run `validator` against valid artifacts (must ACCEPT) and mutations (must REJECT).

    "positive" = the validator flags an artifact as bad (rejects it). Under that
    convention:
      - false positive = a VALID artifact wrongly rejected (false alarm).
      - false negative = a MUTATION wrongly accepted (missed).

    Returns a verdict dict:
      - trustworthy: True only if there are no false positives and no false negatives.
    """
    false_positives = [a for a in valid_artifacts if validator(a)]   # valid rejected
    false_negatives = [m for m in mutations if not validator(m)]     # mutation accepted
    return {
        "trustworthy": not false_positives and not false_negatives,
        "valid_count": len(valid_artifacts),
        "mutation_count": len(mutations),
        "accepted_valid": len(valid_artifacts) - len(false_positives),
        "rejected_mutations": len(mutations) - len(false_negatives),
        "false_positives": false_positives,
        "false_negatives": false_negatives,
    }


def remove_fact_mutations(text: str, facts: list[str]) -> list[tuple[str, str]]:
    """Generate mutations by removing each fact's occurrences from `text`.

    Returns [(fact, mutated_text), ...]. For a fact-coverage validator, each
    mutated text is missing at least one fact and therefore must be rejected.
    Facts absent from `text` are skipped.
    """
    mutations = []
    for f in facts:
        mutated = re.sub(re.escape(f), "", text, flags=re.IGNORECASE)
        if mutated != text:
            mutations.append((f, mutated))
    return mutations
