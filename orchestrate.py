#!/usr/bin/env python3
"""Prompt Orchestrator: rough message -> one exact prompt, no rubbish.

Local mode (default): T-Decision router classifies the message
(task_type / prompt_framework / needs_clarification), then a minimal
deterministic template assembles the prompt. No generation, no invented
facts, original wording preserved verbatim.

Rewrite mode (--rewrite): sends the orchestrator instruction + message to
a free model route via ask-free for a true semantic rewrite.
WARNING: external model — never use --rewrite for business/confidential
data. Local mode never leaves this machine.

Usage:
  python3 orchestrate.py "make my app faster"
  python3 orchestrate.py --json "compare top local decision models under 1B"
  python3 orchestrate.py --rewrite "fix the login bug"
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROUTER_DIR = Path.home() / "workspace" / "decision-router"
sys.path.insert(0, str(ROUTER_DIR))

METHOD = {
    "step_by_step_engineering": "Work step by step: inspect first, make the smallest correct change, test it, report the verified result.",
    "evidence_backed_research": "Use current sources. Cite every key claim. Separate fact from opinion and state uncertainty.",
    "structured_table_comparison": "Compare in one table on the same criteria for every option, then give the recommendation and why.",
    "concise_direct": "Answer directly. No background, no filler.",
    "critique_and_verify": "Check assumptions first. List errors/risks with evidence, then the corrected version.",
}

OUTPUT = {
    "coding": "Working code + how it was tested.",
    "deep_research": "Findings with sources, then conclusion.",
    "analysis_strategy": "Decision, reasons, risks, next action.",
    "browser_automation": "Confirmation of what was done, with evidence. Stop and ask before any payment, signup or irreversible step.",
    "writing_editing": "The finished text only, unless changes need explaining.",
    "quick_fact": "The answer only, with source if it can change.",
}

DONE = {
    "coding": "Tests pass or the exact failure is shown.",
    "deep_research": "Every claim traces to a cited source.",
    "analysis_strategy": "One clear decision with its basis stated.",
    "browser_automation": "End state verified on the page, not assumed.",
    "writing_editing": "Text is final and ready to send/use.",
    "quick_fact": "Answer verified, not guessed.",
}


def assemble(message: str, route) -> str:
    task = route.task_type.label
    framework = route.prompt_framework.label
    lines = [f"Task: {message.strip()}"]
    if route.needs_clarification:
        lines.append("")
        lines.append("Before starting, ask me:")
        from templates import CLARIFICATION_QUESTIONS
        for q in CLARIFICATION_QUESTIONS[task]:
            lines.append(f"- {q}")
        lines.append("Do not guess these. Everything else: use sensible defaults.")
        return "\n".join(lines)
    lines.append(f"Method: {METHOD[framework]}")
    lines.append("Rules: Use only facts given or verified. Do not invent numbers, names, files or results. If something is unverified, say UNVERIFIED.")
    lines.append(f"Output: {OUTPUT[task]}")
    lines.append(f"Done when: {DONE[task]}")
    return "\n".join(lines)


def rewrite(message: str) -> str:
    instruction = (Path(__file__).parent / "ORCHESTRATOR_PROMPT.md").read_text()
    prompt = instruction.replace("{PASTE YOUR MESSAGE HERE}", message)
    proc = subprocess.run(
        [str(Path.home() / "workspace" / "bin" / "ask-free"), prompt],
        capture_output=True, text=True, timeout=180,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        raise SystemExit(f"ask-free failed: {proc.stderr.strip()[:300]}")
    return proc.stdout.strip()


def main() -> int:
    ap = argparse.ArgumentParser(description="Rough message -> exact prompt, no rubbish.")
    ap.add_argument("message", nargs="+", help="your rough message")
    ap.add_argument("--json", action="store_true", help="JSON with route + prompt")
    ap.add_argument("--rewrite", action="store_true",
                    help="semantic rewrite via free model route (external; never for business data)")
    args = ap.parse_args()
    message = " ".join(args.message).strip()
    if not message:
        ap.error("empty message")

    if args.rewrite:
        print(rewrite(message))
        return 0

    from router import DecisionRouter, RouterConfig

    with DecisionRouter(RouterConfig()) as router:
        route = router.route(message)
    prompt = assemble(message, route)

    if args.json:
        print(json.dumps({
            "input": message,
            "task_type": route.task_type.label,
            "task_probability": round(route.task_type.probability, 3),
            "prompt_framework": route.prompt_framework.label,
            "framework_probability": round(route.prompt_framework.probability, 3),
            "needs_clarification": route.needs_clarification,
            "clarification_probability": round(route.needs_clarification_probability, 3),
            "prompt": prompt,
        }, indent=2))
    else:
        print(prompt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
