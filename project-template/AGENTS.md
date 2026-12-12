# Project Instructions

## Project context
- Summarize the repository purpose here.
- List primary stack/frameworks here.
- List important architecture boundaries here.

## Commands
- Install: `<command>`
- Dev: `<command>`
- Test: `<command>`
- Lint: `<command>`
- Typecheck: `<command>`
- Build: `<command>`

## Engineering rules
- Follow existing repository patterns before introducing new abstractions.
- Keep changes scoped to the user request.
- Do not change public APIs, database schemas, dependencies, auth/security behavior, or deployment configuration unless required.
- Add/update targeted tests for behavior changes.
- Prefer focused validation first; expand only when risk requires it.

## Smart Router

Keep the selected Root model. Handle small, sequential or tightly coupled work, including simple UI steps, directly.
Use `$smart-router` to delegate independent work when it improves quality, time or total usage. There is no minimum agent count or required role sequence.
For a substantial independent UI workflow, prefer `browser_operator` (gpt-6.1-terra). Only one agent controls a given UI session at a time.
Reserve extra Astra agents for exceptional high-risk review. This restriction does not apply to Astra Root. Root integrates and verifies results.
Only if this turn actually used the `$smart-router` skill to route work or a subagent logged usage, run the installed skill’s `scripts/token_report.py` before replying and append its Markdown unchanged when enabled. Do not generate a token report for an ordinary single-agent task.
