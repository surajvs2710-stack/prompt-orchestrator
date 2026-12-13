# Prompt Orchestrator

**Rough message in → one exact prompt out. No rubbish.**

By **Suraj Singh**. Licence: [Apache-2.0](LICENSE).

You type the way you think — short, rough, half-specified. An AI receiving
that message has to guess the missing pieces, and guesses change results.
Prompt Orchestrator sits in front of the AI: it converts your rough message
into one exact, ready-to-run prompt that preserves your intent, names,
numbers, dates and constraints exactly, invents nothing, and turns genuinely
missing critical detail into at most 3 targeted questions instead of silent
guesses.

## Two ways to use it

### 1. Paste prompt — works with any AI, zero install

Open [`ORCHESTRATOR_PROMPT.md`](ORCHESTRATOR_PROMPT.md), copy the whole
thing, paste it into any AI chat, and replace `{PASTE YOUR MESSAGE HERE}`
with your rough message. The AI replies with **only** the exact prompt —
nothing else. Then run that prompt wherever you like.

### 2. Local CLI — classification on your machine, nothing leaves it

`orchestrate.py` uses the companion **Decision Router** (a small local
classifier) to label your message with a task type, a prompt framework and
a needs-clarification flag, then assembles a minimal prompt from a
deterministic template. There is no text generation in local mode: your
wording is preserved verbatim, so nothing can be invented.

```bash
git clone <this-repo-url> prompt-orchestrator
git clone <decision-router-repo-url> decision-router   # sibling directory
cd prompt-orchestrator
python3 orchestrate.py "make my app faster"
python3 orchestrate.py --json "compare top local decision models under 1B"
```

Requirements: Python 3.10+. The CLI itself uses only the standard library.
The Decision Router checkout must sit next to this repo as
`../decision-router`, or point `DECISION_ROUTER_DIR` at it:

```bash
DECISION_ROUTER_DIR=/path/to/decision-router python3 orchestrate.py "fix the login bug"
```

(See the Decision Router repo for its own model setup — the classifier
model weights are downloaded separately under their own licence.)

### Optional: semantic rewrite with your own model

`--rewrite` sends the orchestrator instruction plus your message to a model
command **you** configure, for a true semantic rewrite instead of template
assembly:

```bash
ASK_FREE_BIN=/path/to/your-model-cli python3 orchestrate.py --rewrite "fix the login bug"
```

`ASK_FREE_BIN` must be an executable that takes the full prompt as its
single argument and prints the rewritten prompt to stdout. If it is unset,
the CLI stops with an error explaining this — it never falls back to some
built-in external service.

> **Warning:** `--rewrite` sends your message to an external model. Never
> use it for confidential, personal or business data. Local mode and the
> paste prompt (in a chat you control) are the safe defaults.

## What the output looks like

A clear message becomes a five-line prompt:

```text
Task: <your message, verbatim>
Method: <how to work, chosen by the router's framework label>
Rules: Use only facts given or verified. Do not invent numbers, names, files or results. If something is unverified, say UNVERIFIED.
Output: <what to deliver, chosen by the task type>
Done when: <one verifiable check>
```

A vague message becomes a clarification prompt instead of a guess:

```text
Task: make my app faster

Before starting, ask me:
- Which language, framework, repository, or existing files should this use?
- What is the current behaviour, error, or failing case?
- What constraints and acceptance criteria apply (performance, security, compatibility, tests, output format)?
Do not guess these. Everything else: use sensible defaults.
```

`--json` prints the same prompt plus the router's labels and probabilities
(`task_type`, `prompt_framework`, `needs_clarification`), which is handy for
scripting. Note the router probabilities are uncalibrated ranking scores,
not true probabilities.

## Rules baked in

- Intent, names, numbers, dates and constraints are preserved exactly.
- No invented facts, files, tools, context or requirements.
- No roleplay, praise, filler, generic advice or repeated instructions.
- Only the sections the task needs, in order:
  Task / Input / Constraints / Steps / Output / Done when.
- Critical missing detail → `[ASK: ...]`, maximum 3. Optional preferences
  get sensible defaults silently — never a question.
- Output format is stated only when it matters.
- "Done when" is one verifiable check, not a wish.
- As short as possible while staying exact. Shorter is better.

## Limitations

- Local mode classifies and assembles; it does not rewrite your wording.
  If your message itself is tangled, use the paste prompt or `--rewrite`.
- Local mode needs the companion Decision Router checkout and its model;
  without it the CLI stops with setup instructions (the paste prompt needs
  nothing).
- `--rewrite` quality depends entirely on the model command you configure,
  and it is external — see the confidentiality warning above.
- The router can misclassify. The `--json` labels make that visible, and
  the assembled prompt always keeps your original wording verbatim so a
  wrong label adds a wrong method line, never wrong facts.

## For AI agents

Start with [`AGENTS.md`](AGENTS.md) (file map, invariants, how to run and
extend) and [`llms.txt`](llms.txt) (machine-readable index). Architecture:
[`docs/HOW_IT_WORKS.md`](docs/HOW_IT_WORKS.md).

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). Short version: keep it exact,
keep it short, invent nothing.

## Licence and author

Apache License 2.0 — see [`LICENSE`](LICENSE).
Author: **Suraj Singh**.
