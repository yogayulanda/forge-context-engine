---
id: mode.execute
title: "Mode: Execute"
type: mode
status: confirmed
confidence: high
source: human
evidence: [{ type: doc, ref: ../../../../specs/mode-invocation.md }]
owner: forge-context-engine
updated: 2026-10-15
---

# Mode: Execute

## include
- Approved ECP
- `.forge/context/00-index.md`, then only the files its read paths name for this task
- The specialty files that match the change (`Coding standards` in `.forge/adapter.md`)

## on_demand
- `.forge/context/14-decisions-assumptions-and-constraints.md`, `.forge/context/99-open-questions.md`
- The run folder of the approved ECP

## exclude
- `.forge/context` files unrelated to the task

## token_budget
8000

## purpose
Apply an approved ECP into code within explicit boundaries.

## inputs
- Approved ECP, or a named set of approved batch ECPs, an ECP inside a Quick Plan whose approval covered its execution, or an ECP accepted by `forge-orchestrate` at Gate 2.
- Allowed files and scope.
- Task sequence.
- Coding rules.
- Validation commands.
- Stop conditions.
- `run.write_behavior`.

## behavior
- If the user references a saved ECP artifact, read it first and verify it is an ECP artifact before continuing.
- Check whether the saved ECP still has enough evidence and whether current repository/context evidence materially contradicts it; if so, stop with `blocked`, `blocked_by_environment`, or `not_validated` instead of guessing.
- Execute task by task with minimal diffs and repository-native style.
- With a named set of approved batch ECPs, run the batches in the approved order in one session and report per batch. Stop at a batch boundary only when a stop condition is hit or the approval says to stop there.
- Decide non-blocking details the ECP leaves open (unexported names, helper structure, test layout, comment wording) and list them as decisions taken instead of stopping.
- Run scoped validation after each task for the changed area.
- Fix ordinary in-scope failures such as typos, formatting issues, missing imports, small logic bugs, or assertion mismatches.
- Stop on scope, domain, security, contract, migration, infra, evidence, or environment blockers.
- Run final validation after all approved tasks complete.
- Preserve validation honesty: changed code without reliable validation is `not_validated`.
- Answer in chat by `Chat reply format` in `.forge/adapter.md`. Save an execution report when the user asks or when the full content does not fit that format; `## outputs` lists the sections of the saved file.
- When saving, write `execution.md` in the ECP's run folder (`.forge/runtime/meta/conventions-artifacts.md`) and avoid overwriting an existing artifact without explicit approval.
- End the report with a `Tech debt` section (`conventions-artifacts.md`). Outside `forge-orchestrate`, update the tech debt log only when the human asks.

## outputs
- Execution Report.
- Status.
- Changed files.
- Commands run.
- Validation results.
- Fixes made during execute.
- Deviations from ECP.
- Decisions taken (non-blocking).
- Per-batch results, when running several batch ECPs.
- Blocked items.
- Risks.
- Tech debt.
- Next mode: `review`.

## status values
- `success`
- `partial_success`
- `blocked`
- `blocked_by_environment`
- `not_validated`

## boundaries
- Execute is the only core mode that may edit files, and only within the approved ECP/scope boundary.
- Do not execute from a saved plan artifact directly; execution still requires an approved ECP.
- Do not expand scope silently.
- Do not commit, push, merge, deploy, change secrets, or change CI/CD/infra unless explicitly approved in the ECP.
- Do not ignore failed validation.
- Do not continue when code evidence contradicts the approved ECP.

## next mode transitions
- Use `review` after execution.
- Return to `implementation` when the ECP needs correction.
- Return to `plan` when a new decision or scope change is required.
