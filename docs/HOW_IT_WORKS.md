# How Prompt Orchestrator works

Prompt Orchestrator converts a rough human message into one exact,
ready-to-run prompt. It exists in two forms that share one set of rules:
a paste-into-any-AI prompt, and a local CLI that classifies and assembles
deterministically. Author: Suraj Singh. Licence: Apache-2.0.

## The rules (the actual product)

Everything in this repo implements the 8 rules in
[`ORCHESTRATOR_PROMPT.md`](../ORCHESTRATOR_PROMPT.md):

1. Preserve intent, names, numbers, dates and constraints exactly;
   never invent facts, files, tools, context or requirements.
2. No rubbish: no roleplay, praise, filler, generic advice, repeated
   instructions or empty sections.
3. Only the sections the task needs, in order:
   Task / Input / Constraints / Steps / Output / Done when.
4. The task is a clear command: verb + object + result.
5. Critical missing detail becomes `[ASK: ...]`, maximum 3 questions.
   Optional preferences get sensible defaults silently.
6. Output format only when it matters.
7. "Done when" is one verifiable check, not a wish.
8. As short as possible while staying exact.

## Flow

```mermaid
flowchart TD
    A[Rough message] --> B{Which form?}
    B -->|Paste prompt| C[ORCHESTRATOR_PROMPT.md + message<br/>into any AI chat]
    C --> D[AI returns only the exact prompt]
    B -->|Local CLI| E[orchestrate.py]
    E --> F{--rewrite?}
    F -->|yes| G[Substitute message into<br/>ORCHESTRATOR_PROMPT.md]
    G --> H[Run $ASK_FREE_BIN with prompt<br/>as single argument - external model]
    H --> D
    F -->|no - local mode| I[Decision Router classifies:<br/>task_type, prompt_framework,<br/>needs_clarification]
    I --> J{Needs clarification?}
    J -->|yes| K[Verbatim task + up to 3<br/>targeted questions, do not guess]
    J -->|no| L[Deterministic assembly:<br/>Task verbatim / Method / Rules /<br/>Output / Done when]
    K --> D
    L --> D
```

## Components

### `ORCHESTRATOR_PROMPT.md` — the spec

A self-contained instruction for any AI: the 8 rules plus a
`{PASTE YOUR MESSAGE HERE}` placeholder inside `<message>` tags. The AI
must output only the converted prompt. This file is the reference
behaviour; the CLI is an offline approximation of it.

### `orchestrate.py` — the local CLI

Python 3.10+, standard library only. Three paths:

- **Local mode (default).** Imports `DecisionRouter` and `RouterConfig`
  from the companion Decision Router checkout, found at
  `../decision-router` relative to this repo or at `$DECISION_ROUTER_DIR`.
  The router labels the message; `assemble()` maps the labels through
  three lookup tables (`METHOD` by framework, `OUTPUT` and `DONE` by
  task type) and inserts the user's message **verbatim**. No text is
  generated, so no fact can be invented and nothing leaves the machine.
  If the router checkout is absent, the CLI exits with setup instructions
  rather than guessing or calling an external service.
- **Clarification path.** When the router flags
  `needs_clarification`, assembly emits the verbatim task plus up to 3
  questions from the router's `templates.CLARIFICATION_QUESTIONS` for
  that task type, with an explicit "do not guess these" instruction.
  This is the CLI form of rule 5.
- **Rewrite mode (`--rewrite`).** Substitutes the message into
  `ORCHESTRATOR_PROMPT.md` and runs the executable named by
  `$ASK_FREE_BIN` with the full text as its single argument, printing
  stdout. This gives a true semantic rewrite from whatever model the
  user configures. It is the only off-machine path, it is opt-in, and
  the CLI refuses to run it when `ASK_FREE_BIN` is unset or not
  executable. Never send confidential data through it.

`--json` exposes the router labels and (uncalibrated) scores alongside
the prompt for scripting.

### Decision Router — the companion classifier

A separate repo by the same author. It runs a small local model and
returns `task_type` (coding, deep_research, analysis_strategy,
browser_automation, writing_editing, quick_fact), `prompt_framework`
(step_by_step_engineering, evidence_backed_research,
structured_table_comparison, concise_direct, critique_and_verify) and a
needs-clarification flag, plus the per-task clarification questions.
Its model weights are downloaded separately under their own licence;
this repo contains no weights.

## Design decisions

- **Verbatim task line.** Local mode never paraphrases the user. A
  misclassification can add a wrong method line, but can never corrupt
  names, numbers or constraints (rule 1 by construction).
- **Deterministic assembly.** Same message + same router = same prompt.
  Auditable, testable, no sampling surprises.
- **Clarify, don't guess.** Vagueness is surfaced as at most 3 questions
  instead of being papered over with invented detail.
- **External rewrite is user-configured.** No built-in endpoint, key or
  model route ships in this repo; `ASK_FREE_BIN` is the whole interface
  (prompt in as one argument, prompt out on stdout), so any local or
  hosted model CLI can be plugged in.
- **Environment-only configuration.** `DECISION_ROUTER_DIR` and
  `ASK_FREE_BIN` are the only settings. No config files, no secrets, no
  personal paths.

## Limitations

- Local mode classifies; it does not untangle badly written messages.
  Use the paste prompt or `--rewrite` for semantic cleanup.
- Classification quality is bounded by the companion router; `--json`
  makes its labels visible so mistakes are easy to spot.
- Router scores are uncalibrated ranking scores, not probabilities.
