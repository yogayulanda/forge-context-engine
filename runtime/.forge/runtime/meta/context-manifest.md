---
id: meta.context-manifest
title: Context Manifest
type: meta
status: confirmed
confidence: high
source: human
evidence:
  - { type: doc, ref: ../../adapter.md }
owner: forge-context-engine
updated: 2026-12-26
---

# Context Manifest

Routing map for Forge files. Use it only when you do not know which file to open. The load order lives in `.forge/adapter.md` `Bootstrap`.

| Need | File |
|---|---|
| Which context files fit a task | `.forge/context/00-index.md` |
| What a mode loads, does, and returns | `.forge/runtime/modes/<mode>.md` |
| Shared rules and the scoped convention index | `.forge/runtime/meta/conventions.md` |
| Decisions, assumptions, constraints | `.forge/context/14-decisions-assumptions-and-constraints.md` |
| Open questions | `.forge/context/99-open-questions.md` |
| Repository terms | `.forge/context/98-glossary.md` |
| Readiness factors, only for `ai-readiness` | `.forge/runtime/meta/ai-readiness-factors.md` |
| Security checklists, one file at a time | `.forge/runtime/meta/security/README.md` |
| Saved plans, ECPs, reports, reviews | `.forge/generated/runs/<YYYY-MM-DD>-<slug>/` (`conventions-artifacts.md`) |
| Known tech debt | `artifacts.tech_debt_file`, default `docs/tech-debt.md` |
| Proposed context changes | `.forge/context-patches/` |

Never loaded by default: `.forge/temp/`, `.forge/cache/`, `.forge/context-archive/`, `status: deprecated` files, all of `.forge/context` at once, or every linked workspace repository.

## Context Layouts

- Current (v2): numbered files such as `.forge/context/02-architecture.md`.
- Legacy (v1): no `00-index.md`. Pick the matching file by name under `.forge/context/`. `forge update` does not migrate it; preview with `forge migrate-context --dry-run`.
