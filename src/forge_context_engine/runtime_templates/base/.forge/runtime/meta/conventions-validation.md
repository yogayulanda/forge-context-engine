---
id: meta.conventions-validation
title: Validation & Testing Conventions
type: meta
status: confirmed
confidence: high
source: human
evidence:
  - { type: doc, ref: ../../../../specs/mode-invocation.md }
  - { type: doc, ref: ../../../../specs/artifact-lifecycle.md }
owner: forge-context-engine
updated: 2026-06-03
---

# Validation & Testing Conventions

Load this file when the task involves validation reporting, test expectations, review evidence, prerequisite checks, or missing validation behavior.

---

## Runtime Validation Semantics

Validation reporting must never imply success without evidence.

### Status Meanings

The mode file owns its status list. Use its exact lowercase values.

| Mode | Status | Use when |
|---|---|---|
| `execute` | `success` | Approved scope is complete and reliable validation evidence exists |
| `execute` | `partial_success` | Work or validation is incomplete |
| `execute` | `blocked` | A contract, approval, ownership, security, or runtime-behavior question is open |
| `execute` | `blocked_by_environment` | A required tool, runtime, or service is unavailable |
| `execute` | `not_validated` | Code changed but no reliable validation ran |
| `review` | `accept` | Implementation and validation evidence are sufficient; no blocking finding |
| `review` | `request_changes` | Code, tests, or docs must change first |
| `review` | `needs_more_validation` | Evidence is missing or covers only part of the change |
| `review` | `blocked` | A required decision, contract, or runtime fact is missing |
| `implementation` | `ecp_ready` | Every value `execute` needs is concrete |
| `implementation` | `blocked_by_decision`, `needs_more_evidence`, `needs_plan_approval` | A human decision, repository evidence, or plan approval is missing |

### Prerequisite Checks

Before running validation or tests, check required prerequisites for the attempted command: language/runtime tools (`go`, `node`), formatters (`gofmt`), package managers (`npm`, `pnpm`, `yarn`), dependency/codegen/protobuf tools, Docker/compose, and explicitly required broker/database/test infra.

Missing tooling is `blocked_by_environment`, not an implementation failure and not `blocked`.

### Validation Section Structure

Validation sections must separate:
- Prerequisites checked.
- Commands or checks executed.
- What failed.
- What could not run.
- What remains unvalidated.

Name the exact manual action, for example `Run go test ./... after installing Go`, `Kafka integration needs a running broker`, or `Replay/DLQ flow not validated`.

### Validation Scope Grouping

Validation reporting must group validated scope by applicable category: unit, integration, e2e, smoke, rollback, migration, runtime validation, and contract validation.

Validation reporting must separate automated checks, manual validation, infra-dependent validation, and production-like verification.

Runtime-sensitive testing must explicitly address retryable failures, non-retryable failures, DLQ expectations, duplicate/idempotent replay, and partial replay when relevant.

Validation reports must surface unvalidated risk areas and must not imply full validation, production readiness, or complete coverage without evidence.

---

## Validation Semantics Rule

Validation lives in **multiple layers**. Context must preserve where each rule is enforced — never flatten everything into "required fields".

### Validation Layers

| Layer | Where | What it does | How to read in code |
|---|---|---|---|
| Handler / API | `internal/handler/*` (or routes) | Transport-level shape, format, range | Validators on request DTOs, OpenAPI/proto annotations |
| Service | `internal/service/*` (or use-cases) | Business validation, empty-checks, normalization | Functions like `sanitize<X>Input`, explicit `if x == "" return error` |
| Database | `migrations/*`, schema | `NOT NULL`, `CHECK`, `UNIQUE`, FK | SQL DDL + index definitions |
| Repository | `internal/repository/*` | Persistence-time fallback, defaults, transaction boundary | Code paths like `if x.IsZero() { x = now }` |
| Business intent | ADRs, product spec | Why a rule exists | Cross-reference between code and `.forge/context/06-business-rules-and-flows.md` |
| Inferred | active `.forge/context/*.md` entries labeled `inferred` | AI-derived guesses (still needs validation) | — |

### Mandatory Distinctions

When documenting a field constraint, the context must state:

1. **At which layer is it enforced?** (service / handler / DB / repository)
2. **What is the failure mode?** (returns error, demoted to default, DB-rejected)
3. **Is it consistent across layers?** (e.g. service-required + DB-NOT NULL = aligned; service-optional + DB-CHECK = different concerns)

### Anti-Pattern

```
❌ "required: user_id, channel, direction, transaction_time"
   (flattens 4 different validation realities into one false claim)

✅ Service-required (empty-check): user_id, channel
   DB-constrained (CHECK): direction (∈ debit|credit)
   Repository fallback: transaction_time (zero → now)
```

### Source-of-Truth Order

When validation evidence conflicts:
1. **Code** wins (service code, schema DDL, repository code).
2. **ADR** for intent ("why").
3. **Existing context** is least authoritative — corrected against #1 and #2.

If business intent is unclear (a field is DB-constrained but never service-validated, and no ADR explains why), record an unknown with priority `important`.
