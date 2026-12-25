---
id: meta.conventions-context
title: Curated Context Conventions
type: meta
status: confirmed
confidence: high
source: human
evidence:
  - { type: doc, ref: ../../../../specs/mode-invocation.md }
owner: forge-context-engine
updated: 2026-12-26
---

# Curated Context Conventions

Load this file when writing or checking `.forge/context`: `init`, `update-context`, `verify-context`, `ai-readiness`, or a context patch.

## What Belongs in Context

Keep a fact in `.forge/context` only when every answer is yes:
- Is it specific to this repository?
- Is there current evidence for it?
- Will it stay true after the current task?
- Will future work need it?
- Is it missing from existing context and source documents?

Never store logs, plans, ECPs, reports, scratch notes, generic AI advice, or ideas without evidence.

| Path | Holds |
|---|---|
| `.forge/context/` | Curated, durable facts |
| `.forge/generated/` | Working artifacts; never context by itself |
| `.forge/context-patches/` | Proposed context changes until a human accepts them |
| `.forge/context-archive/` | Legacy reference only |

A `Context Impact Check` runs per task inside `review`. A full `Context Quality Audit` is a separate milestone check; do not run it on every task.

## Front Matter

Existing files without front matter stay valid. When a file has it, use these fields:

```yaml
---
id: <zone>.<name>                # for example context.architecture
title: <human-readable title>
type: meta|core|layer|system|knowledge|mode|generated
status: confirmed|inferred|assumption|unknown|deprecated
confidence: high|medium|low
source: human|ai|hybrid
evidence:
  - { type: code|doc|adr|human|external, ref: <path|url> }
owner: <team-or-ref>
updated: YYYY-MM-DD
---
```

File names use `kebab-case.md`. ADR files use `ADR-NNNN-title.md`, are append-only, and are superseded instead of deleted.

## Confidence and Promotion

- `source: ai` with `status: inferred` defaults to `medium`. Use `high` only when repository evidence proves the claim directly, for example a module name in `go.mod`.
- Missing evidence is not evidence: no `CODEOWNERS` file means owner `unknown`.
- `assumption` becomes `inferred` with evidence, and `inferred` becomes `confirmed` only with recorded human confirmation.
- When code at an `evidence` path changes, `confirmed` drops to `inferred` until checked again.

## Where Facts Go

- One fact has one home. Other files point to it by file path; they do not copy it.
- Unknowns go to `.forge/context/99-open-questions.md` with a classification from `conventions.md`.
- Assumptions, decisions, constraints, and planned ADRs go to `.forge/context/14-decisions-assumptions-and-constraints.md`.
- Unknown owner: write `owner: unresolved` (not `TBD`) and record one open question `U-OWN` for the whole repository.
- Terms go to `.forge/context/98-glossary.md`. When all entries share a status, state it once above the table.

## Existing AI Files

Content from `.ai/`, `.cursor/`, old wrappers, or ad-hoc notes is reference only. Re-check it against code, then rewrite it with status and evidence. Never copy it verbatim. Conflicts become open questions.

## Areas With Evidence Only

Describe an area only when the repository contains it. Infrastructure needs Terraform, Helm, Kubernetes manifests, deploy scripts, or deployment logic in CI/CD. Database migrations, build targets, `.env.example`, and a local Dockerfile are not enough.

## Workspace and Service Context

- Service context is authoritative for its own repository. Workspace context covers only linked services, ownership, dependency flow, and cross-repo planning.
- Read the service repository's own `.forge/context` for service facts, and cite the repository each cross-repo claim came from.
