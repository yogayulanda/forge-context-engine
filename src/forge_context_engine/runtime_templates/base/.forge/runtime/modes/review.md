---
id: mode.review
title: "Mode: Review"
type: mode
status: confirmed
confidence: high
source: human
evidence: [{ type: doc, ref: ../../../../specs/mode-invocation.md }]
owner: forge-context-engine
updated: 2026-12-25
---

# Mode: Review

## include
- Git diff / changed files
- `policy` block in `.forge/forge.config.yaml`
- `.forge/context/00-index.md`, then only the files its read paths name for this task
- The specialty files that match the change (`Coding standards` in `.forge/adapter.md`)

## on_demand
- `.forge/runtime/meta/security/branch-review.md` and `.forge/runtime/agents/specialties/security.md`, when `risk check` below matches
- Approved plan, ECP, execution report, and validation results
- `.forge/context/14-decisions-assumptions-and-constraints.md`, `.forge/context/99-open-questions.md`
- The run folder of the change under review

## exclude
- `.forge/context` files unrelated to the task

## token_budget
6000

## purpose
Inspect a plan, ECP, or executed result against goal alignment, scope boundaries, validation evidence, risk policy, security expectations, lifecycle compliance, and context impact.

## inputs
- Approved plan when available.
- ECP when available.
- Execution report when available.
- Git diff / changed files when available.
- Validation results when available.
- Relevant `.forge/context`.
- Policy config.

## risk check
Do this first in every review, before you look for findings.

1. Read `policy.high_risk_areas` from `.forge/forge.config.yaml`.
2. Compare every changed file with that list by what the code does, not by its name. A change to login, session, or token code is `authentication`. A change to a permission, role, or ownership check, or to code that reads or writes a record by an ID from the request (IDOR), is `authorization`.
3. When an area matches, you are unsure, or the human asks for a security review, load both files and apply them to the diff: `.forge/runtime/meta/security/branch-review.md`, and the `As reviewer` section of `.forge/runtime/agents/specialties/security.md` (or `.forge/agents/security.md` when it exists).
4. Put the result in the report as `Risk Check`: each matched area with its file, and the checklist files you loaded; or `none` with the reason. Without `Risk Check`, or with a match and a checklist not loaded, the verdict cannot be `accept`.

## behavior
- Check goal alignment, scope drift, lifecycle boundary compliance, validation evidence, risk/safety, security, and context impact.
- If the user references a saved execution report artifact, read it first and verify it is an execution report artifact before continuing.
- Check whether the saved report still has enough evidence and whether current repository/context evidence materially contradicts it; if so, return `needs_more_validation` or `blocked`.
- Inspect security-sensitive areas when relevant: auth/authz, input validation, sensitive data exposure, secret handling, injection risk, IDOR, SSRF, file upload, and OWASP-relevant risks.
- Use the `security-scan` scenario, not review mode, for a scan of existing code beyond the diff.
- Assess whether follow-up execute work or a context patch is needed.
- Run a small per-task Context Impact Check; do not turn routine review into a full context quality audit.
- Use `update_needed: false` when changes stay internal and do not affect durable repository knowledge.
- Use `update_needed: true` when changes affect durable repository knowledge such as architecture boundaries, public API behavior, domain rules, security boundaries, operational conventions, repository structure, service/system responsibilities, dependency/provider behavior, testing/validation conventions, workflow conventions, or durable decisions/constraints.
- Use `update_needed: unknown` when evidence is insufficient to determine whether durable context should change.
- When `update_needed: true`, propose a reviewable `.forge/context-patches/<date>-<slug>.md` patch instead of editing `.forge/context` directly.
- Treat validation gaps as review findings without becoming execute mode.
- When reviewing executed changes, name the exact diff surface reviewed under `Diff Reviewed`.
- If no diff or changed-file evidence is available, say that explicitly and usually return `needs_more_validation`.
- Answer in chat by `Chat reply format` in `.forge/adapter.md`. Save a review report when the user asks or when the full content does not fit that format; `## outputs` lists the sections of the saved file.
- When saving, write `review.md` in the change's run folder, or a new one (`.forge/runtime/meta/conventions-artifacts.md`), and avoid overwriting an existing artifact without explicit approval.
- End the report with a `Tech debt` section (`conventions-artifacts.md`). Outside `forge-orchestrate`, update the tech debt log only when the human asks.
- Do not fix code directly.

## outputs
- Review Report.
- Verdict.
- Mode Boundary.
- Diff Reviewed.
- Risk Check.
- Summary.
- Critical Findings.
- Major Findings.
- Minor Findings.
- Validation Result Assessment.
- Lifecycle Boundary Assessment.
- Security / Risk Assessment.
- Context Impact.
- Tech debt.
- Recommended Next Step.

## context impact contract
Context Impact:
- `update_needed: true | false | unknown`
- `reason:`
- `affected_context_files:`
  - `.forge/context/...`
- `suggested_context_patch:`
  - `none`
  - `.forge/context-patches/<date>-<slug>.md`

When `update_needed: true`, the suggested patch proposal should be human-reviewable and include:
- Target context file(s)
- Reason
- Evidence
- Proposed update or diff
- Confidence
- Promotion notes stating human review is required before promotion into `.forge/context`

## verdict values
- `accept`
- `request_changes`
- `needs_more_validation`
- `blocked`

## boundaries
- Review mode inspects plan/ECP/diff/results.
- It does not apply fixes, commit, push, merge, or open MR/PR actions; fixes require a separately approved execution flow.
- Do not edit code, produce an ECP, or run broad implementation planning.
- Do not mutate `.forge/context` directly from review mode.
- Do not approve unsupported production-ready or fully validated claims.
- Do not replace current repository evidence with stale context/artifacts.

## next mode transitions
- `accept` -> human decides whether to commit, open MR/PR, request changes, discard the change, or continue normal repo workflow outside Forge. Forge does not commit, push, merge, or open MR/PR automatically.
- `request_changes` -> recommend which findings to fix and offer one reply that approves exactly those fixes, for example "Reply `fix` and I will fix findings 1 and 2". That reply approves `execute` for fixes that touch no high-risk area. For a high-risk finding, the reply starts a `plan` for the fix.
- `needs_more_validation` -> `execute` or manual validation activity.
- `blocked` -> human decision, `plan`, or context patch depending on blocker type.
- A saved review report may inform follow-up planning or a context patch proposal, but it must not auto-apply context changes.
