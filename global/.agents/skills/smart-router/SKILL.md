---
name: smart-router
description: Select roles for substantial independent subtasks or independent reviews where delegation pays off.
---

# Smart Router

Keep the conversation-selected Root model. Only delegate when permitted by applicable instructions or the user's request. For parallel work, delegate only a concrete deliverable with an independent scope. Consider handoff, review and integration costs. Keep simple UI steps and tightly coupled work with Root. There is no minimum agent count. Respect the host concurrency limit without treating it as a target.

## Choose a role for delegated work

| Role | Model | Appropriate task |
| --- | --- | --- |
| explorer | Luna | Locate files, call chains, dependencies, existing patterns and tests |
| researcher | Luna | Focused official documentation or API research |
| tester | Luna | Relevant tests, typecheck, build, reproduction and verification |
| fast_worker | Luna | Obvious, bounded low-risk edits with an established pattern |
| worker | Terra | Normal feature implementation or coherent multi-file changes |
| browser_operator | gpt-6.1-terra | Independent UI workflows in a browser or native app |
| expert | Sol | Subtle bugs, algorithms, concurrency, performance or difficult integration |
| reviewer | Sol | Independent review justified by change scope or risk |
| deep_reviewer | Astra | Exceptional high-risk independent review with costly failure modes |

The restriction on additional Astra subagents does not constrain Astra Root. Do not delegate ordinary work away merely because Root is Astra. Model roles express preferences, not measured guarantees of cost or quality.

## UI workflows

For a substantial independent workflow, prefer `browser_operator` (gpt-6.1-terra). Only one agent controls a given UI session at a time. Hand off the observed state, authorized actions and acceptance criteria. Recheck state on takeover. Prefer purpose-built tools when available. If delegation is unavailable, Root may execute directly within the same permissions unless the user explicitly requires a specific executor. Never bypass a login, confirmation or manual handoff.

## Scope and context

Give each subagent its objective, owned files, constraints, required evidence, and acceptance criteria. Pass only relevant context. Parallelize non-overlapping work; resolve shared contracts before separate workers edit them. Ask for concise conclusions, paths/symbols, validation, and risks rather than full files or transcripts.

Escalate when evidence shows the assigned task exceeds the selected role: unfamiliar interacting contracts may need Terra; subtle root causes or hard architecture may need Sol. An independent Astra review is optional for exceptional risk, not an obligatory final stage.

## Integration and completion

Root reconciles outputs, reviews the actual changes, resolves conflicts, and verifies acceptance criteria. Start with relevant checks and expand only for new changes, failures, or unresolved risks. Do not duplicate completed validation without a reason, and do not accept output merely because a subagent finished.

Follow the global/project token-report rule when routing was actually used. The report switch controls output only. Never delegate just to obtain a report.
