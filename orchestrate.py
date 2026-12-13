#!/usr/bin/env python3
"""Prompt Orchestrator: rough message -> one exact prompt, no rubbish.

Local mode (default): the companion Decision Router classifies the
message (task_type / prompt_framework / needs_clarification), then a
minimal deterministic template assembles the prompt. No generation, no
invented facts, original wording preserved verbatim. The router is
expected as a sibling checkout (../decision-router) or wherever the
DECISION_ROUTER_DIR environment variable points.

Rewrite mode (--rewrite): sends the orchestrator instruction + message
to an external model command for a true semantic rewrite. Set
ASK_FREE_BIN to any executable that takes the full prompt as its single
argument and prints the rewritten prompt to stdout.
WARNING: external model — never use --rewrite for confidential data.
Local mode never leaves this machine.

Usage:
  python3 orchestrate.py "make my app faster"
  python3 orchestrate.py --json "compare top local decision models under 1B"
  ASK_FREE_BIN=/path/to/your-model-cli python3 orchestrate.py --rewrite "fix the login bug"
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
ROUTER_DIR = Path(
    os.environ.get("DECISION_ROUTER_DIR", SCRIPT_DIR.parent / "decision-router")
).expanduser()
if (ROUTER_DIR / "router.py").is_file():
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
        for q in CLARIFICATION_QUESTIONS.get(task, ())[:3]:
            lines.append(f"- {q}")
        lines.append("Do not guess these. Everything else: use sensible defaults.")
        return "\n".join(lines)
    lines.append(f"Method: {METHOD.get(framework, METHOD['concise_direct'])}")
    lines.append("Rules: Use only facts given or verified. Do not invent numbers, names, files or results. If something is unverified, say UNVERIFIED.")
    lines.append(f"Output: {OUTPUT.get(task, 'The result only, with evidence.')}")
    lines.append(f"Done when: {DONE.get(task, 'Result verified, not assumed.')}")
    return "\n".join(lines)


def rewrite(message: str) -> str:
    ask_free = os.environ.get("ASK_FREE_BIN", "").strip()
    if not ask_free:
        raise SystemExit(
            "--rewrite needs your own model route: set ASK_FREE_BIN to an "
            "executable that takes the full prompt as its single argument "
            "and prints the rewritten prompt to stdout, e.g. "
            "ASK_FREE_BIN=/path/to/your-model-cli python3 orchestrate.py "
            '--rewrite "fix the login bug". '
            "Never send confidential data to an external model."
        )
    if shutil.which(ask_free) is None:
        raise SystemExit(f"ASK_FREE_BIN is not an executable: {ask_free}")
    instruction = (SCRIPT_DIR / "ORCHESTRATOR_PROMPT.md").read_text()
    prompt = instruction.replace("{PASTE YOUR MESSAGE HERE}", message)
    proc = subprocess.run(
        [ask_free, prompt],
        capture_output=True, text=True, timeout=180,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        raise SystemExit(f"model command failed: {proc.stderr.strip()[:300]}")
    return proc.stdout.strip()


def main() -> int:
    ap = argparse.ArgumentParser(description="Rough message -> exact prompt, no rubbish.")
    ap.add_argument("message", nargs="+", help="your rough message")
    ap.add_argument("--json", action="store_true", help="JSON with route + prompt")
    ap.add_argument("--rewrite", action="store_true",
                    help="semantic rewrite via the ASK_FREE_BIN model command "
                         "(external; never for confidential data)")
    args = ap.parse_args()
    message = " ".join(args.message).strip()
    if not message:
        ap.error("empty message")

    if args.rewrite:
        print(rewrite(message))
        return 0

    if not (ROUTER_DIR / "router.py").is_file():
        raise SystemExit(
            f"Decision Router not found at {ROUTER_DIR}. Clone it as a "
            "sibling directory (../decision-router) or set "
            "DECISION_ROUTER_DIR to its location. Alternatively use "
            "ORCHESTRATOR_PROMPT.md (paste into any AI) or --rewrite "
            "with ASK_FREE_BIN set."
        )
    try:
        from router import DecisionRouter, RouterConfig

        with DecisionRouter(RouterConfig()) as router:
            route = router.route(message)
        prompt = assemble(message, route)
    except SystemExit:
        raise
    except Exception as exc:  # router present but model/setup incomplete
        raise SystemExit(
            f"Decision Router failed to run ({exc}). Check the Decision "
            "Router setup (model download) in its README, or set "
            "DECISION_ROUTER_DIR to a working checkout. Alternatively use "
            "ORCHESTRATOR_PROMPT.md (paste into any AI) or --rewrite "
            "with ASK_FREE_BIN set."
        ) from exc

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
