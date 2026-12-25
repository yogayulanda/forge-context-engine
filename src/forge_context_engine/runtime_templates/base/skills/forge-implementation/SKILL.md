# forge-implementation

## Purpose
Convert an approved Forge plan into an Execution Context Package (ECP).

## Load
Read `.forge/forge.config.yaml` first. Apply its `run.*` settings. Read `.forge/runtime/modes/implementation.md`. Load the approved plan and only scoped repository context needed for ECP generation. Open `.forge/runtime/meta/conventions.md` only when the mode file leaves a rule unclear.

## Invocation
Use only after human approval of a plan with `status: ready_for_implementation`.

## Focus
Produce a bounded, tool-ready ECP with assumptions, exact likely files, task sequence, coding rules, safety constraints, acceptance criteria, validation commands, stop conditions, and expected execution report format.

## Output
Reply in chat by `Chat reply format` in `.forge/adapter.md`. The ECP itself has status `ecp_ready`, `blocked_by_decision`, `needs_more_evidence`, or `needs_plan_approval`.

## Do NOT
Do not put mode-boundary statements under `Assumptions`. Do not edit code, commit, push, merge, deploy, apply changes, hide blockers, redefine the approved plan, or treat ECP readiness as approval to execute.
