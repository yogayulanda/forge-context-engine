---
id: mode.implementation
title: "Mode: Implementation"
type: mode
status: confirmed
confidence: high
source: human
evidence: [{ type: doc, ref: ../../../../specs/mode-invocation.md }]
owner: forge-context-engine
updated: 2026-10-15
---

# Mode: Implementation

## include
- `.forge/context/00-index.md`, then only the files its read paths name for this task
- The specialty files that match the change (`Coding standards` in `.forge/adapter.md`)
- Approved plan or SDD

## on_demand
- `.forge/context/14-decisions-assumptions-and-constraints.md`, `.forge/context/99-open-questions.md`
- The run folder of the approved plan

## exclude
- `.forge/context` files unrelated to the task

## token_budget
8000

## purpose
Convert an approved plan into an Execution Context Package (ECP).

## inputs
- Approved plan with `status: ready_for_implementation`.
- Relevant `.forge/context`.
- Target adapter/tool.
- Validation commands.
- Risk policy and stop conditions.

## behavior
- Verify the plan is approved before generating execution instructions.
- If the user references a saved plan artifact, read it first and verify it is a plan artifact before continuing.
- Check whether the saved plan still has enough evidence and whether current repository/context evidence materially contradicts it; if so, stop with `needs_more_evidence` or `blocked_by_decision`.
- Produce a bounded, tool-ready ECP.
- When the approved plan is split into batches, produce one ECP per remaining batch in the same response, in execution order, so the human can approve them with one signal. Each batch ECP keeps its own scope, files, validation, and stop conditions.
- Put recurring execution rules (decided conventions, tool versions, details execute may decide itself) into the ECP so execute does not need to stop and ask.
- Keep mode boundaries separate from assumptions carried into the ECP.
- Resolve only execution packaging details that are safe and evidenced.
- Keep universal edit guidance tool-aware: use the smallest safe edit mechanism available in the target tool, then add tool-specific notes only as sub-guidance.
- Answer in chat by `Chat reply format` in `.forge/adapter.md`. Save an ECP artifact when the user asks or when the full content does not fit that format; `## outputs` lists the sections of the saved file.
- When saving, write `ecp.md` in the plan's run folder (`.forge/runtime/meta/conventions-artifacts.md`) and avoid overwriting an existing artifact without explicit approval.
- Do not silently widen scope beyond the approved plan or saved plan artifact.
- Stop if required domain, security, architecture, contract, data, or migration decisions are missing.

## outputs
Execution Context Package (ECP) with:
- Goal.
- Approved scope.
- Non-goals.
- Mode Boundary.
- Assumptions.
- Relevant context.
- Relevant evidence.
- Exact files likely to change.
- Task sequence.
- Coding rules, with the paths of the matching specialty files.
- Safety / security constraints.
- Acceptance criteria.
- Validation commands.
- Stop conditions.
- Expected execution report format.
- Status.
- Batch id and order, when the plan is split into batches.
- Non-blocking details execute may decide itself (for example unexported names, helper structure, test layout, comment wording).
- Step-by-step implementation guidance only inside the approved file/scope boundary.
- Risk notes.
- Target Tool Instructions:
  - Use the smallest safe edit mechanism available in the target tool.
  - For Codex, prefer `apply_patch` for scoped edits.
  - For Claude Code, use its normal file-edit workflow while preserving approved scope.
  - For Copilot, produce the smallest reviewable patch or task guidance according to the active Copilot workflow.

## status values
- `ecp_ready`
- `blocked_by_decision`
- `needs_more_evidence`
- `needs_plan_approval`

## boundaries
- Implementation mode produces an ECP/readiness package only.
- Execution requires explicit approval and `execute` mode. One approval of a Quick Plan with no high-risk area covers both (`Core lifecycle` in `.forge/adapter.md`); then continue with `execute` without asking again.
- Do not edit code, stage, commit, push, merge, deploy, or apply changes. The only file it may write is the saved `ecp.md` in the plan's run folder.
- Do not silently redefine the approved plan.
- Do not produce execution instructions while critical blockers remain.

## next mode transitions
- Use `execute` only after human approval of the ECP, of a named set of batch ECPs, or of a Quick Plan whose approval covered its execution.
- Return to `plan` when the approved plan is insufficient or contradicted by evidence.
