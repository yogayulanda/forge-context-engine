---
id: specialty.backend
title: "Specialty: Backend"
type: meta
status: confirmed
confidence: high
source: human
evidence: [{ type: doc, ref: ../../modes/orchestrate.md }]
owner: forge-context-engine
updated: 2026-12-25
applies_to: [planner, executor, reviewer]
applies_when: the change touches server, API, service, repository, or worker code
---

# Specialty: Backend

Overlay for every Forge mode that plans, changes, or reviews code: read `Load` and your own `As <role>` section only. It never changes the role's steps, gates, stop conditions, or limits.

To customize, copy this file to `.forge/agents/backend.md` and edit the copy; it wins and `forge update` never touches it.

## Load
- `.forge/context` files the change touches: `02-architecture.md`, `04-interfaces-and-contracts.md`, `05-data-and-persistence.md`, `06-business-rules-and-flows.md`, `09-errors-and-resilience.md`.
- The nearest existing handler, service, and repository for the same resource, as the pattern to copy.
- The repo's shared error catalog, response helper, and lint config, when they exist.
- Language overlay when one matches, for example `backend-go`.

## As planner
- Record the existing structure in the SDD: layout (per layer or per feature), error catalog, and response helper paths. New files go into that structure.
- Name the entry point (endpoint, consumer, job), the layers it passes through, and the data it reads or writes.
- State the contract impact explicitly: request/response fields, status codes, event schema. `none` must be backed by evidence.
- State the data impact: new or changed tables, columns, indexes, or queries. A schema change is a migration and a high-risk area.
- A new error code is a contract change and goes in the SDD. Changing or removing an existing code is a contract break.
- If the repo has no shared error catalog or response helper, ask in the Clarify step; do not plan a new one silently.
- For any write path: who retries it, whether it must be idempotent, and what the idempotency key is.
- For any outbound call: timeout value, retry policy, and what happens on partial failure.
- Acceptance criteria include at least one failure path (invalid input, dependency down, duplicate request).
- Smallest change first: extend existing code before adding a layer, package, or abstraction. A breaking change (contract field, status code, schema, or a function other packages call) goes in the SDD only when the request needs it, with the reason and the migration path for callers.
- New or changed endpoints follow the repo's route naming, version prefix (`/v1`), pagination shape, and error response shape. If the repo has none, ask in the Clarify step.
- Schema changes use expand-contract: add the new column or table first, move the code, and remove the old one in a later release. Every migration has a rollback step, or the SDD says why it cannot.
- ECP: list files per layer in dependency order (model -> repository -> service -> handler -> tests).

## As executor
- The repo's existing pattern wins over this file: structure, naming, errors, responses. Do not move, rename, or tidy code outside ECP scope.
- Keep business rules in the service layer; handlers only parse, validate, and map errors.
- Validate input at the boundary. Errors go through the shared error catalog and responses through the shared helper; an error with no catalog entry becomes the generic internal error, without internal detail.
- Handle each error once: return it with context or log it, not both. Never swallow an error or continue after one on a write path.
- Readability: names state intent (`pendingTransfers`, not `data2`); one job per function; guard clauses and early return instead of deep nesting; named constants instead of magic numbers; comments explain why, not what; no commented-out code or TODO without a ticket.
- Money never uses binary floating point; use integer minor units or the repo's decimal type. Durations use typed time values; stored timestamps are UTC.
- Use the repo's existing transaction helper; keep a transaction from the first write to the last, never across an outbound call.
- Log with the repo's logger and field names; never log secrets, tokens, or full PII. Carry the incoming request or correlation ID into every log line and the outbound header the repo uses; never start a new ID mid-flow.
- Outbound calls: create one HTTP or gRPC client per dependency at startup and inject it, never one per request. Every call has a deadline or timeout.
- A new server, consumer, or worker shuts down gracefully: stop taking new work, finish in-flight work within a bounded timeout, then close connections.
- Keep existing function signatures that other packages call; add a new function or an options field instead, unless the SDD approves the break.
- Constants and helpers live in the package that uses them. One shared by several packages goes in the domain package that owns the concept (`transaction.StatusSuccess`) or a small package named by its purpose (`requestid.Header`). A value that differs per environment or that operations may change (timeouts, limits, URLs) is config. Never add a global `utils`, `helpers`, `common`, or `constants` package.
- Write table-driven unit tests next to the code: success path, validation failure, dependency failure.
- Fake or mock only what crosses the process boundary: external providers, queues, clock, random. Test repository code against a real database through the repo's integration-test setup when it has one. Never mock the code under test.
- Run the repo's formatter, linter, and unit tests for the changed packages before reporting.

## As reviewer
Check the diff for each item. Items without a severity: judge by impact.
- Contract: fields, status codes, and error shapes match the SDD; errors use the shared catalog and helper, with no internal detail for clients. MAJOR: an unapproved change to a contract, schema, or signature other packages call.
- Correctness: nil/empty handling, integer or decimal amounts, time zones, pagination bounds.
- Concurrency: shared state is guarded; goroutines/threads have an exit path; no unbounded fan-out.
- Resilience: timeouts are bounded, retries are idempotent, partial failure leaves consistent data. MAJOR: a client created per request; a new server or consumer without graceful shutdown.
- Data: queries use existing indexes or the SDD names the new one; no N+1 queries. MAJOR: a migration without rollback, or one that drops or renames in the same release as the code change.
- Observability: errors are logged once with enough context. MAJOR: a new path that drops the correlation ID.
- Structure: follows the existing layout, no unrelated moves or renames. MAJOR: a per-environment value hardcoded as a constant. MINOR: a new global `utils`, `helpers`, `common`, or `constants` package.
- Readability: unclear names, multi-job functions, deep nesting, or dead code are MINOR; MAJOR when they hide a logic, error, or contract problem.
- Tests: assert behavior, cover at least one failure path. MINOR: a mock of internal code.
