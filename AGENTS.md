# AGENTS.md — instructions for AI coding agents

This repo is **Prompt Orchestrator** by Suraj Singh (Apache-2.0): it turns
a rough human message into one exact, ready-to-run prompt. Read this file
before changing anything. Human-facing overview: `README.md`.
Machine-readable index: `llms.txt`. Design: `docs/HOW_IT_WORKS.md`.

## File map

| File | What it is |
|---|---|
| `ORCHESTRATOR_PROMPT.md` | The paste-into-any-AI prompt. The product in its purest form: 8 rules + a `{PASTE YOUR MESSAGE HERE}` placeholder. |
| `orchestrate.py` | Local CLI (Python 3.10+, standard library only). Classifies via the companion Decision Router, assembles a deterministic prompt; optional `--rewrite` via a user-configured model command. |
| `README.md` | Human documentation: usage, output format, rules, limitations. |
| `AGENTS.md` | This file. |
| `llms.txt` | Machine-readable summary + annotated file index for LLMs. |
| `docs/HOW_IT_WORKS.md` | Architecture: flow, components, extension points. |
| `CONTRIBUTING.md` | Contribution rules. |
| `LICENSE` | Apache License 2.0. Do not edit. |

## How `orchestrate.py` works

Three paths, chosen in `main()`:

1. **Local mode (default).** Imports `DecisionRouter`/`RouterConfig` from
   the companion Decision Router checkout — a sibling directory
   (`../decision-router`) or `$DECISION_ROUTER_DIR`. The router returns a
   route object with `task_type`, `prompt_framework` (each with `.label`
   and `.probability`), `needs_clarification` (bool) and
   `needs_clarification_probability`. `assemble()` then builds the prompt
   deterministically from the `METHOD` / `OUTPUT` / `DONE` lookup tables
   keyed by those labels. The user's message is inserted **verbatim**.
   If the router checkout is missing, the CLI exits with setup
   instructions — it must never silently fall back to an external service.
2. **Clarification path.** If `route.needs_clarification` is true,
   `assemble()` instead emits the verbatim task plus up to 3 targeted
   questions from the router's `templates.CLARIFICATION_QUESTIONS[task]`,
   and the instruction not to guess them. No method/output lines.
3. **Rewrite mode (`--rewrite`).** Reads `ORCHESTRATOR_PROMPT.md`,
   substitutes the message for `{PASTE YOUR MESSAGE HERE}`, and passes the
   whole text as a single argument to the executable named by the
   `ASK_FREE_BIN` environment variable, printing its stdout. If
   `ASK_FREE_BIN` is unset or not executable, exit with a clear error.
   This is the only path that can send data off-machine, and only to a
   command the user configured themselves.

`--json` wraps local mode output as JSON: `input`, `task_type`,
`task_probability`, `prompt_framework`, `framework_probability`,
`needs_clarification`, `clarification_probability`, `prompt`.
Router probabilities are uncalibrated ranking scores — never present them
as true probabilities.

Task labels: `coding`, `deep_research`, `analysis_strategy`,
`browser_automation`, `writing_editing`, `quick_fact`.
Framework labels: `step_by_step_engineering`, `evidence_backed_research`,
`structured_table_comparison`, `concise_direct`, `critique_and_verify`.
Unknown labels must degrade to the generic fallbacks in `assemble()`,
never crash.

## Run and test

```bash
python3 orchestrate.py --help
python3 orchestrate.py "make my app faster"          # clarification path
python3 orchestrate.py --json "compare top local decision models under 1B"
ASK_FREE_BIN=/path/to/model-cli python3 orchestrate.py --rewrite "fix the login bug"
python3 -m py_compile orchestrate.py                  # syntax check
```

There is no test suite in this repo yet; if you add behaviour, add tests
and document how to run them here. Local-mode runs need the Decision
Router sibling checkout (and its model) present; `--help`, the
missing-router error and the unset-`ASK_FREE_BIN` error must work without
it.

## Invariants — do not break these

1. **Preserve intent, names, numbers, dates and constraints exactly.**
   Local mode inserts the user's message verbatim; never paraphrase it.
2. **No invented facts.** No fabricated files, tools, context, numbers or
   requirements — in output prompts, docs or code comments.
3. **Maximum 3 `[ASK: ...]` / clarification questions**, only for critical
   detail whose guess would change the result. Optional preferences get
   sensible defaults silently.
4. **No filler.** No roleplay, praise, generic advice, repeated
   instructions or empty sections in generated prompts.
5. **Section order** when sections are used:
   Task / Input / Constraints / Steps / Output / Done when.
   "Done when" is one verifiable check.
6. **Privacy:** local mode never leaves the machine. `--rewrite` goes only
   to the user-configured `ASK_FREE_BIN`; never hardcode an external
   endpoint, model route or personal path. Warn about confidential data
   wherever `--rewrite` is documented.
7. **No personal/absolute paths** (`~/...`, `/home/...`) in code or docs.
   Use repo-relative paths and the `DECISION_ROUTER_DIR` / `ASK_FREE_BIN`
   environment variables.
8. **No secrets** in the repo, ever. Configuration is environment-only.

## Extension points

- New task/framework labels: add entries to `METHOD`, `OUTPUT`, `DONE`
  in `orchestrate.py` (and matching clarification questions in the
  Decision Router's `templates.py`).
- New output formats: add a flag in `main()`; keep `--json` keys stable.
- Alternative classifiers: anything returning the route shape described
  above can replace the Decision Router import; keep the missing-router
  error path.
- The paste prompt (`ORCHESTRATOR_PROMPT.md`) is the spec: if CLI
  behaviour and the prompt disagree, align the CLI to the prompt's rules.
