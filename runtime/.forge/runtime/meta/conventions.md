---
id: meta.conventions
title: Conventions Index & AI Operational Contract
type: meta
status: confirmed
confidence: high
source: human
evidence:
  - { type: doc, ref: ../../../../specs/mode-invocation.md }
owner: forge-context-engine
updated: 2026-12-26
---

# Conventions

Index of scoped rules, plus the rules every mode shares. Load it when `.forge/adapter.md` and the mode file do not answer a question about evidence, unknowns, or scope.

## Scoped Convention Files

Load only the file the task needs.

| File | Load when |
|---|---|
| `conventions-context.md` | Writing or checking `.forge/context`: front matter, status and confidence, ownership, what belongs in context |
| `conventions-evidence.md` | Evidence requirements, source citation, drift, implicit constraint extraction, table role classification |
| `conventions-validation.md` | Validation reporting, status meanings, prerequisite checks, where a rule is enforced |
| `conventions-risk.md` | Risk levels, governance checks, safety boundaries, source exposure, secret handling |
| `conventions-language.md` | Naming, engineering style, context language, reference stability |
| `conventions-git.md` | Branch names, commit messages, MR/PR titles and bodies |
| `conventions-artifacts.md` | Saving plans, ECPs, reports, and reviews (run folder names); the tech debt log |

## Scoped Loading

- Start with the mode file and the smallest relevant code surface. If one or two files ground the answer, stop there.
- Mode sections: load `include` entries when relevant to the task, `on_demand` entries only for a concrete evidence need, and `exclude` entries never by default.
- Expand only for a named reason: contract ambiguity, unclear ownership, drift, cross-repo reference, incident blast radius, or governance risk.
- `token_budget` is a target range, not a hard cap. When safe reasoning needs more, report `CONTEXT_BUDGET_LIMITED` with the missing evidence, the affected conclusion, and the targeted expansion. Loading everything stays forbidden.
- Keep loading details quiet; one `Scoped context loaded` line is enough. Always surface blockers, missing evidence, validation limits, and risks.

## Status Vocabulary

| Status | Meaning | Basis for decisions |
|---|---|---|
| `confirmed` | Verified against evidence | Yes |
| `inferred` | AI-derived with evidence | No |
| `assumption` | Temporary, no evidence yet | No |
| `unknown` | Acknowledged gap; guessing is forbidden | No |
| `deprecated` | No longer applies; not loaded | No |

## Unknowns

| Classification | Typical trigger | Behavior |
|---|---|---|
| `blocking` | Contract authority, ownership, SLA, compliance, destructive migration, security, production topology, retry/DLQ, event schema | Stop. `run.interaction: manual`: ask the minimum decision question. `auto`: return the mode's blocking status. |
| `proposed-default` | Low-risk, reversible operational choice | Continue; label the value `proposed`, `not confirmed`. It never becomes a fact without human confirmation. |
| `informational` | Optional optimization, non-critical ambiguity | Record only. |

## AI Operational Contract

1. Propose status changes; never promote your own claim. Without evidence, the highest status is `assumption`.
2. Never present an `inferred` or `assumption` claim as fact.
3. Never invent architecture, APIs, services, databases, integrations, ownership, business rules, or ADRs. Cite an ADR only when its file exists.
4. Counts and names must match the repository exactly. When code and context disagree, code wins; report the drift.
5. Treat other AI files (`.ai/`, `.cursor/`, old wrappers) as reference, not as evidence.
6. Never display, copy, summarize, or store raw secrets or raw PII.
7. `run.interaction: auto` never asks conversational questions and never auto-approves HIGH-risk decisions. `forge-orchestrate` may pass Gate 1 automatically only for an SDD with no high-risk area, and Gate 2 only for the invoked request.
8. Worker agents and the review-to-fix loop exist only inside `forge-orchestrate`, bounded to one request and 2 fix rounds. No other mode adds schedulers, executors, CI/CD, deploy behavior, or persistent memory.
