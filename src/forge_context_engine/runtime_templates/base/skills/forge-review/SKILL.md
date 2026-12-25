# forge-review

## Purpose
Inspect executed result against approved plan, ECP, validation evidence, risk policy, security expectations, and context impact.

## Load
Read `.forge/forge.config.yaml` first. Apply its `run.*` settings. Read `.forge/runtime/modes/review.md` and do its `risk check` before anything else. Load only scoped evidence needed to review the requested change. Open `.forge/runtime/meta/conventions.md` only when the mode file leaves a rule unclear.

## Invocation
Use when the user asks for MR-style review, correctness/risk assessment, validation honesty, security review, boundary preservation, context impact, or reviewer focus.

## Focus
Prioritize goal alignment, scope drift, lifecycle boundary compliance, validation evidence, risk/safety, security impact, and context impact.

## Output
Reply in chat by `Chat reply format` in `.forge/adapter.md`. The review itself has one verdict: `accept`, `request_changes`, `needs_more_validation`, or `blocked`.

## Do NOT
Do not implement changes, produce an ECP, replace execution, broad-load unrelated context, or add orchestration/runtime behavior. Keep review-mode boundary statements separate from findings and assumptions.
