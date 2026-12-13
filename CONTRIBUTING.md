# Contributing

Thanks for helping make rough messages exact. This is a small repo with a
strict idea; contributions that keep it exact and short are welcome.

## Ground rules

- **Invent nothing.** Docs, examples and generated prompts must not
  fabricate facts, files, tools, numbers or requirements.
- **Preserve the invariants** in [`AGENTS.md`](AGENTS.md): verbatim user
  wording in local mode, maximum 3 clarification questions, no filler,
  section order Task / Input / Constraints / Steps / Output / Done when.
- **Privacy first.** Local mode must never leave the machine. No hardcoded
  external endpoints, model routes, personal paths or secrets — use the
  `DECISION_ROUTER_DIR` / `ASK_FREE_BIN` environment variables.
- **Shorter is better.** If a change adds words without adding exactness,
  it probably does not belong.

## Making a change

1. Read `README.md`, `AGENTS.md` and `ORCHESTRATOR_PROMPT.md` first — the
   paste prompt is the spec; the CLI follows it.
2. Keep `orchestrate.py` standard-library-only, Python 3.10+.
3. Test what you touched:
   - `python3 orchestrate.py --help`
   - `python3 -m py_compile orchestrate.py`
   - With a Decision Router sibling checkout: one clear message and one
     vague message (clarification path), plus `--json`.
   - `--rewrite` with `ASK_FREE_BIN` unset must fail with the clear error.
4. Update `README.md`, `AGENTS.md`, `llms.txt` and `docs/HOW_IT_WORKS.md`
   in the same change if behaviour, flags or files change.
5. In your pull request, state what changed, why, and the exact commands
   you ran with their results. Unrun checks must be labelled unrun.

## Licence

By contributing you agree your contribution is licensed under the
Apache License 2.0, the same licence as this project (see `LICENSE`).
