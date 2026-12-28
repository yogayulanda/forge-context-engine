---
id: mode.plan
title: "Mode: Plan"
type: mode
status: confirmed
confidence: high
source: human
evidence: [{ type: doc, ref: ../../../../specs/mode-invocation.md }]
owner: forge-context-engine
updated: 2026-10-15
---

# Mode: Plan

## include
- `.forge/context/00-index.md`, then only the files its read paths name for this task
- The specialty files that match the change (`Coding standards` in `.forge/adapter.md`)
- `.forge/context/14-decisions-assumptions-and-constraints.md`, `.forge/context/99-open-questions.md`

## on_demand
- Contracts/events/data/API/runtime/security context when needed for risk or evidence

## exclude
- `.forge/context` files unrelated to the task

## token_budget
5000

## purpose
Convert developer intent into a reviewable Quick Plan or SDD.

## inputs
- Developer intent.
- Relevant `.forge/context`.
- Scoped current repository evidence.
- Risk policy from config.

## behavior
- Choose Quick Plan for small, clear, low-risk work.
- Choose SDD for domain, data, public API, security/auth, database migration, multi-system, high-risk, ambiguous, roadmap, or major architecture work.
- Show selected plan type and reason.
- Keep mode boundaries separate from user/request assumptions.
- Preserve evidence, assumptions, unknowns, and decisions needed.
- State assumptions explicitly when the request is ambiguous, even for small changes.
- Keep small-change output concise, but still include acceptance criteria and validation commands.
- Prefer the smallest relevant code surface and evidence set that can support the plan.
- For changes to existing behavior, first map the affected surface area before locking scope: inspect all discoverable call sites, references, entry points, handlers, routes, tests, and configuration touchpoints that materially affect the change.
- Treat scope as incomplete when only a subset of known usages has been inspected and there is evidence of additional references.
- For an SDD, close the plan before `ready_for_implementation`: verify Current Evidence against the code and collect every decision needed in one Unknowns / Decisions Needed list, so the human can answer in one round.
- In Implementation Split, group workstreams into the fewest reviewable batches. Merge work that shares files, validation, or outcome; split only when risk, boundary, or review need differs.
- Answer in chat by `Chat reply format` in `.forge/adapter.md`. Save a plan artifact when the user asks or when the full content does not fit that format; `## outputs` lists the sections of the saved file.
- When saving, write `plan.md` in the run folder (`.forge/runtime/meta/conventions-artifacts.md`) and avoid overwriting an existing artifact without explicit approval.
- Saved plans are working artifacts only; they are not approved by creation alone and are not durable context.

## outputs
Quick Plan:
- Plan type selected: Quick Plan.
- Reason.
- Mode Boundary.
- Assumptions.
- Goal.
- Scope.
- Non-goals.
- Relevant Context / Evidence.
- Affected Surface Inventory.
- Likely Changes.
- Risks.
- Acceptance Criteria.
- Validation Commands.
- Next Step.
- Status.

SDD:
- Plan type selected: SDD.
- Reason.
- Mode Boundary.
- Goal.
- Problem / Context.
- Requirements.
- Non-goals.
- Current Evidence.
- Affected Surface Inventory.
- Assumptions.
- Unknowns / Decisions Needed.
- Architecture / System Impact.
- Risk Areas.
- Proposed Approach.
- MVP Path.
- Full-Version Path.
- Acceptance Criteria.
- Validation Commands.
- Implementation Split.
- Next Step.
- Status.

## status values
- `ready_for_implementation`
- `blocked_by_decision`
- `needs_more_context`

## boundaries
- Plan mode is read-only.
- No files are edited, staged, committed, pushed, or applied in this mode. The only file it may write is the saved `plan.md` in its run folder.
- Do not produce ECP task instructions.
- Do not treat the plan as approved. Human approval is required before `implementation`.
- Use only the final plan status vocabulary above.

## next mode transitions
- `ready_for_implementation` -> human approval -> `implementation`. For a Quick Plan with no high-risk area, ask once for the plan and its execution (`Core lifecycle` in `.forge/adapter.md`).
- `blocked_by_decision` -> developer decision.
- `needs_more_context` -> scoped evidence gathering or `ask`.
