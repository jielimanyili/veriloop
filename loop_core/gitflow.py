"""Git branch/PR tracking for model outputs.

Each generator's candidate lives on a branch; the orchestrator opens a PR for
review (deterministic validators + grounded feedback); a single consolidated PR
is the human gate to main. See ADR-0007.

Branch naming:
  phase-<N>-model-<name>    one per generator
  phase-<N>-dev             integration target for model PRs
  phase-<N>-consolidated    orchestrator's chosen result (targets main)
"""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Optional


class GitFlow:
    """Thin wrapper over `git` + `gh` for the branch/PR workflow.

    The orchestrator performs all git operations on behalf of models: models
    produce text; only the Claude CLI could otherwise operate git (DeepSeek
    cannot), so this keeps the workflow provider-agnostic.
    """

    def __init__(self, repo: str | Path, remote: str = "origin", base: str = "main"):
        self.repo = Path(repo)
        self.remote = remote
        self.base = base

    # -- low-level --
    def git(self, *args: str) -> str:
        p = subprocess.run(["git", *args], cwd=self.repo, capture_output=True, text=True)
        if p.returncode != 0:
            raise RuntimeError(f"git {' '.join(args)} failed: {p.stderr.strip()[:2000]}")
        return p.stdout.strip()

    def gh(self, *args: str) -> str:
        p = subprocess.run(["gh", *args], cwd=self.repo, capture_output=True, text=True)
        if p.returncode != 0:
            raise RuntimeError(f"gh {' '.join(args)} failed: {p.stderr.strip()[:2000]}")
        return p.stdout.strip()

    # -- branch naming --
    @staticmethod
    def model_branch(phase: int, model: str) -> str:
        return f"phase-{phase}-model-{model}"

    @staticmethod
    def dev_branch(phase: int) -> str:
        return f"phase-{phase}-dev"

    @staticmethod
    def consolidated_branch(phase: int) -> str:
        return f"phase-{phase}-consolidated"

    # -- branch ops --
    def checkout(self, ref: str) -> None:
        self.git("checkout", ref)

    def create_branch(self, name: str, base: str | None = None) -> None:
        self.git("checkout", base or self.base)
        self.git("checkout", "-b", name)

    def commit_all(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-m", message)

    def push(self, branch: str, set_upstream: bool = True) -> None:
        args = ["push"]
        if set_upstream:
            args += ["-u"]
        args += [self.remote, branch]
        self.git(*args)

    # -- PR ops --
    def pr_create(self, title: str, body: str, base: str, head: str,
                  label: Optional[str] = None) -> str:
        args = ["pr", "create", "--title", title, "--body", body,
                "--base", base, "--head", head]
        if label:
            args += ["--label", label]
        return self.gh(*args)  # returns the PR URL

    def pr_comment(self, pr: str, body: str) -> None:
        self.gh("pr", "comment", pr, "--body", body)

    def pr_merge(self, pr: str, method: str = "--merge") -> None:
        self.gh("pr", "merge", pr, method)

    # -- workflow helpers --
    def stage_candidate(self, phase: int, model: str, files: dict[str, str],
                        message: str, label: str = "model-candidate") -> str:
        """Create a model branch with the candidate files, push, open PR -> dev.

        `files` maps repo-relative paths to file contents. Each commit message
        should carry the trace_id to link the PR to loop-log/traces.jsonl.
        """
        branch = self.model_branch(phase, model)
        dev = self.dev_branch(phase)
        self.create_branch(branch, self.base)  # clean diff from main
        for path, content in files.items():
            target = self.repo / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        self.commit_all(message)
        self.push(branch)
        return self.pr_create(
            title=f"[phase-{phase}] model {model}: candidate",
            body=message,
            base=dev,
            head=branch,
            label=label,
        )
