# Prompt Orchestrator

Rough message in → one exact prompt out. No rubbish.

## Two ways

1. **Paste prompt** (`ORCHESTRATOR_PROMPT.md`) — paste into any AI,
   replace the message placeholder, get only the exact prompt back.

2. **Local CLI** (`orchestrate.py`) — T-Decision router classifies the
   message locally (nothing leaves this machine), then assembles a
   minimal prompt: Task / Method / Rules / Output / Done when.
   Vague messages get 3 targeted questions instead of guesses.

```bash
cd ~/workspace/prompt-orchestrator
python3 orchestrate.py "make my app faster"
python3 orchestrate.py --json "compare top local decision models under 1B"
python3 orchestrate.py --rewrite "fix the login bug"   # external free model; NEVER for business data
```

## Rules baked in
- Intent, names, numbers, dates, constraints preserved exactly.
- No invented facts, files, tools or requirements.
- No roleplay, praise, filler or repeated instructions.
- Missing critical detail → [ASK: ...], max 3. Optional preferences
  get sensible defaults silently.
- Output format stated only when it matters.
- "Done when" is one verifiable check.

## Verified 2026-12-14
- "make my app faster" → clarification prompt with 3 questions.
- FTS5 coding task → coding 0.982, exact 5-line prompt.
- --rewrite login-speed message → clean Task/Input/Steps/Done prompt
  with one [ASK] for tech stack.
