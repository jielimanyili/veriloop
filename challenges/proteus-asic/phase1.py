"""Phase 1: parse requirements from the challenge URL via multi-model extraction.

Runs the loop: fetch URL -> dispatch to all generator models in parallel ->
save candidates -> LLM-judge for completeness/accuracy -> (orchestrator
consolidates SPEC.md separately).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from loop_core.config import list_models, load_roster
from loop_core.dispatch import dispatch
from loop_core.fetch import snapshot
from loop_core.orchestrate import generate

CHALLENGE_URL = "https://blog.janestreet.com/protocol-emulator-asic-competition/"
HERE = Path(__file__).resolve().parent

EXTRACT_PROMPT = """You are extracting a machine-readable requirements specification from a challenge description.

Extract and structure the following, as precisely as possible, citing exact numbers:

1. Objective (1-3 sentences)
2. Hard constraints (process, area/tiles, pins, clock, timing, supply, tooling)
3. Functional requirements (what it must do; baseline vs stretch goals)
4. Submission requirements (what artifacts must be delivered)
5. Judging criteria (what is weighed, in order of importance)
6. Deadlines and logistics (dates, prizes, sign-up/submission)
7. Open questions / ambiguities that need clarification

Format as Markdown with clear sections. Do NOT editorialize or add your own design ideas — extract only what the challenge states.

CHALLENGE TEXT:
{text}
"""

JUDGE_PROMPT = """You are judging requirements extractions for completeness and accuracy.

Rubric (score 1-10 each):
- completeness: are ALL constraints, numbers, and requirements captured?
- accuracy: are numbers and facts reproduced exactly (no hallucination)?
- structure: is it clearly organized and machine-readable?
- concision: is it free of fluff and editorializing?

For each candidate below, return a JSON object:
{{"scores": {{"<candidate_name>": {{"completeness": int, "accuracy": int, "structure": int, "concision": int}}}}, "rationale": "..."}}

CANDIDATES:
{candidates}
"""


def main() -> None:
    roster = load_roster()
    generators = [m["name"] for _, m in list_models(roster, "generator")]
    judge = [m["name"] for _, m in list_models(roster, "judge")][0]
    print(f"generators={generators} judge={judge}")

    prov = snapshot(CHALLENGE_URL, HERE / "snapshot")
    text = (HERE / "snapshot" / "challenge.md").read_text(encoding="utf-8")
    print(f"snapshotted: {prov['html_bytes']} html bytes, {prov['md_chars']} md chars, "
          f"sha256_html={prov['sha256_html'][:16]}... fetched_at={prov['fetched_at']}")

    prompt = EXTRACT_PROMPT.format(text=text)
    results = generate(prompt, generators, step="phase1-extract")
    out_dir = HERE / "artifacts" / "phase1-candidates"
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in sorted(results):
        res = results[name]
        (out_dir / f"{name}.md").write_text(res.text, encoding="utf-8")
        print(f"{name}: {res.summary()} ({len(res.text)} chars)")

    # Deterministic completeness check (the primary oracle for extraction).
    from loop_core.validate import check_facts

    facts = (HERE / "facts.txt").read_text(encoding="utf-8").splitlines()
    print("--- deterministic fact coverage ---")
    for name in sorted(results):
        missing = check_facts(results[name].text, facts)
        print(f"{name}: {'COMPLETE' if not missing else 'missing: ' + ', '.join(missing)}")

    candidates_blob = "\n\n".join(f"### {name}\n{res.text}" for name in sorted(results))
    judge_res = dispatch(
        JUDGE_PROMPT.format(candidates=candidates_blob), judge, step="phase1-judge"
    )
    (out_dir / "judge.txt").write_text(judge_res.text, encoding="utf-8")
    print("JUDGE:", judge_res.summary())
    print(judge_res.text)


if __name__ == "__main__":
    main()
