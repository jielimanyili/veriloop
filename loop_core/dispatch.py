"""Uniform dispatch to every model in the roster, with full trace logging.

Providers:
  - anthropic     -> driven via the `claude` CLI (reads ANTHROPIC_API_KEY)
  - openai-compat -> OpenAI-compatible chat-completions (DeepSeek, etc.)

Every call is recorded by TraceLogger to loop-log/traces.jsonl.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from dataclasses import dataclass, field
from typing import Any, Optional

from .config import find_model, list_models, load_roster
from .log import TraceLogger


@dataclass
class DispatchResult:
    provider: str
    model: str
    role: str
    text: str
    reasoning: Optional[str] = None
    tokens_in: Optional[int] = None
    tokens_out: Optional[int] = None
    cost_usd: Optional[float] = None
    duration_s: float = 0.0
    raw: dict[str, Any] = field(default_factory=dict)

    def summary(self) -> str:
        s = (
            f"[{self.provider}/{self.model} ({self.role})] "
            f"{self.tokens_in or '?'}in/{self.tokens_out or '?'}out "
            f"{self.duration_s:.1f}s"
        )
        if self.cost_usd is not None:
            s += f" ${self.cost_usd:.4f}"
        return s


def _run_claude(prompt: str, model_id: str, system: Optional[str]) -> dict[str, Any]:
    cmd = ["claude", "-p", prompt, "--model", model_id, "--output-format", "json"]
    if system:
        cmd += ["--append-system-prompt", system]
    start = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    dur = time.time() - start
    if proc.returncode != 0:
        raise RuntimeError(f"claude CLI failed (rc={proc.returncode}): {proc.stderr[:2000]}")
    raw = _parse_claude_json(proc.stdout)
    usage = raw.get("usage") or {}
    text = raw.get("result") or raw.get("content") or raw.get("text") or ""
    if not isinstance(text, str):
        text = json.dumps(text) if text else ""
    input_tokens = (
        (usage.get("input_tokens") or 0)
        + (usage.get("cache_creation_input_tokens") or 0)
        + (usage.get("cache_read_input_tokens") or 0)
    )
    return {
        "text": text,
        "reasoning": None,
        "tokens_in": input_tokens,
        "tokens_out": usage.get("output_tokens"),
        "cost_usd": raw.get("total_cost_usd"),
        "duration_s": dur,
        "raw": raw,
    }


def _parse_claude_json(stdout: str) -> dict[str, Any]:
    try:
        obj = json.loads(stdout)
        if isinstance(obj, dict):
            return obj
    except json.JSONDecodeError:
        pass
    for line in stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
            if isinstance(obj, dict) and ("result" in obj or "type" in obj):
                return obj
        except json.JSONDecodeError:
            continue
    return {}


def _run_openai_compat(prompt, model_id, system, temperature, base_url, api_key):
    from openai import OpenAI

    client = OpenAI(base_url=base_url, api_key=api_key)
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    kwargs: dict[str, Any] = {"model": model_id, "messages": messages}
    if temperature is not None:
        kwargs["temperature"] = temperature
    start = time.time()
    resp = client.chat.completions.create(**kwargs)
    dur = time.time() - start
    msg = resp.choices[0].message
    usage = resp.usage
    return {
        "text": msg.content or "",
        "reasoning": getattr(msg, "reasoning_content", None),
        "tokens_in": usage.prompt_tokens if usage else None,
        "tokens_out": usage.completion_tokens if usage else None,
        "cost_usd": None,
        "duration_s": dur,
        "raw": {"id": getattr(resp, "id", None), "model": getattr(resp, "model", None)},
    }


def _run_anthropic_api(prompt, model_id, system, temperature, api_key):
    import anthropic

    client = anthropic.Anthropic(api_key=api_key)
    kwargs = {
        "model": model_id,
        "max_tokens": 16384,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system:
        kwargs["system"] = system
    if temperature is not None:
        kwargs["temperature"] = temperature
    start = time.time()
    resp = client.messages.create(**kwargs)
    dur = time.time() - start
    text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
    usage = resp.usage
    return {
        "text": text,
        "reasoning": None,
        "tokens_in": usage.input_tokens if usage else None,
        "tokens_out": usage.output_tokens if usage else None,
        "cost_usd": None,
        "duration_s": dur,
        "raw": {"id": resp.id, "model": resp.model},
    }


def dispatch(
    prompt: str,
    model: str,
    step: str = "",
    system: Optional[str] = None,
    temperature: Optional[float] = None,
    roster: Optional[dict] = None,
    logger: Optional[TraceLogger] = None,
) -> DispatchResult:
    roster = roster or load_roster()
    logger = logger or TraceLogger()
    prov_name, m = find_model(roster, model)
    provider = roster["providers"][prov_name]

    if provider["type"] == "cli":
        result = _run_claude(prompt, m["id"], system)
    elif provider["type"] == "anthropic-api":
        api_key = os.environ.get(provider.get("api_key_env", "ANTHROPIC_API_KEY"), "")
        if not api_key:
            raise RuntimeError(f"missing {provider.get('api_key_env', 'ANTHROPIC_API_KEY')} for provider {prov_name}")
        result = _run_anthropic_api(prompt, m["id"], system, temperature, api_key)
    elif provider["type"] == "openai-compat":
        base_url = os.environ.get(provider["base_url_env"], "")
        api_key = os.environ.get(provider["api_key_env"], "")
        if not api_key:
            raise RuntimeError(f"missing {provider['api_key_env']} for provider {prov_name}")
        result = _run_openai_compat(prompt, m["id"], system, temperature, base_url, api_key)
    else:
        raise RuntimeError(f"unknown provider type {provider['type']!r}")

    res = DispatchResult(
        provider=prov_name,
        model=m["name"],
        role=m.get("role", "generator"),
        text=result["text"],
        reasoning=result["reasoning"],
        tokens_in=result["tokens_in"],
        tokens_out=result["tokens_out"],
        cost_usd=result.get("cost_usd"),
        duration_s=result["duration_s"],
        raw=result["raw"],
    )

    logger.log(
        step=step,
        provider=prov_name,
        model=m["name"],
        model_id=m["id"],
        role=m.get("role", "generator"),
        prompt=prompt,
        system=system,
        response=res.text,
        reasoning=res.reasoning,
        tokens_in=res.tokens_in,
        tokens_out=res.tokens_out,
        cost_usd=res.cost_usd,
        duration_s=res.duration_s,
    )
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description="Dispatch a prompt to a roster model.")
    ap.add_argument("--model", help="model name, e.g. sonnet, deepseek-chat, anthropic/opus")
    ap.add_argument("--prompt", help="prompt text")
    ap.add_argument("--system", default=None)
    ap.add_argument("--step", default="manual")
    ap.add_argument("--list", action="store_true", help="list roster models and exit")
    args = ap.parse_args()

    roster = load_roster()
    if args.list:
        for prov, m in list_models(roster):
            print(f"{prov:12s} {m['name']:18s} role={m.get('role'):10s} id={m['id']}")
        return

    if not args.model or not args.prompt:
        ap.error("--model and --prompt are required unless --list is given")

    res = dispatch(args.prompt, args.model, step=args.step, system=args.system, roster=roster)
    print(res.summary())
    print("--- response ---")
    print(res.text)


if __name__ == "__main__":
    main()
