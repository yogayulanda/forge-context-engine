---
id: meta.conventions-git
title: Branch, Commit & MR/PR Conventions
type: meta
status: confirmed
confidence: high
source: human
evidence:
  - { type: doc, ref: ../modes/orchestrate.md }
owner: forge-context-engine
updated: 2026-12-25
---

# Branch, Commit & MR/PR Conventions

Load this file only when a tool creates a branch, writes a commit message, or writes an MR/PR title or body. Under `forge-orchestrate` that is the orchestrator at preflight (branch) and Publish (commit, MR/PR); workers never commit. Settings come from the `git` block in `.forge/forge.config.yaml`; a missing key uses the default shown here.

## Repository first
- A repo rule wins over this file: `CONTRIBUTING.md`, a commit-lint config (`commitlint.config.*`, `.commitlintrc*`), a branch rule in docs, or an MR/PR template.
- With `git.commit_style: auto` (default), read the last 20 non-merge subjects (`git log --no-merges -20 --format=%s`). Use Conventional Commits when most of them already follow it or when no single style covers most of them; otherwise copy the dominant style (for example `JIRA-123 Add retry`).

## Slug
- Lower-case ASCII kebab-case, only `a-z`, `0-9`, and `-`; at most 40 characters; names the change, not the tool (`add-transfer-idempotency-key`, not `forge-run` or `fix-2`).
- The same slug names the branch and every artifact of the run.

## Branch
- `git.branch_pattern`, default `{type}/{ticket}-{slug}`, for example `feature/PAY-123-add-transfer-limit`. Placeholders: `{type}`, `{ticket}`, `{slug}`, `{date}` (`YYYY-MM-DD`).
- `{type}` comes from the change type: `feat` -> `feature`, `fix` -> `fix`, `refactor` -> `refactor`, anything else -> `chore`.
- `{ticket}` is the ticket ID from the SDD `Ticket` field, or from the request before the SDD exists, kept as written. When there is none, drop `{ticket}` and one separator next to it: `feature/{ticket}-{slug}` becomes `feature/{slug}`. Never invent a ticket ID.
- The branch name is short; the explanation of the change goes in the commit body and the MR/PR `Summary`.
- The branch must not be a protected branch from `.forge/runtime/meta/git-guard-rules.json` or the remote default branch.

## Commit message
Conventional Commits 1.0.0 shape, in English:

```text
<type>(<scope>): <subject>

<body: why the change is needed and what it changes, wrapped at 72 characters>

Refs: <ticket>
Forge-Plan: .forge/generated/plans/<YYYY-MM-DD>-<slug>-plan.md
```

- `type`: `feat`, `fix`, `refactor`, `perf`, `test`, `docs`, `build`, `ci`, `chore`. Pick by the main effect on users of the code, not by file type.
- `scope`: one of `git.commit_scopes` when that list is not empty; otherwise the main package, module, or service name; omit `(<scope>)` when the change spans several.
- `subject`: imperative mood (`add`, not `added`), lower-case start, no trailing period, the whole first line at most 72 characters.
- Breaking contract change: `!` after the type or scope and a `BREAKING CHANGE: <what breaks>` footer. It must match an approved contract change in the SDD.
- `Refs:` only when a ticket ID is known. `Forge-Plan:` only under `forge-orchestrate`, and only when the repository commits `.forge/`.
- No AI attribution: no `Co-authored-by:` line for an AI tool, no `Generated with` line, and no session link, in commits and MR/PR text. The human explicitly asks for this, so it overrides the tool's default. Keep `Co-authored-by:` for people.
- One orchestrated run is one commit. No `WIP`, `fix review`, or `misc` commits.
- Apply `Output redaction` in `.forge/adapter.md`: no secrets, production identifiers, or customer data in any line.

## MR/PR
- Title: the commit subject line.
- Body: when the repo has an MR/PR template (`.github/pull_request_template.md`, `.github/PULL_REQUEST_TEMPLATE/`, `.gitlab/merge_request_templates/`, `docs/pull_request_template.md`, or a root `PULL_REQUEST_TEMPLATE.md`), fill every section of it and append `Forge artifacts` below. Otherwise use these sections in order:
  1. `Summary`: one to three sentences on what changes.
  2. `Why`: the problem or request, with the ticket link when known.
  3. `Changes`: changed files or areas, grouped by layer.
  4. `Validation`: each command run and its real result; any `blocked_by_environment` run named with its reason.
  5. `Risk and gates`: high-risk areas touched or `none`, contract, data, or dependency impact, and the gate trace (Gate 1 human or automatic, Gate 2, review rounds).
  6. `Forge artifacts`: paths of the SDD, ECP, execution report, test report, review, and orchestration report.
- Keep it scannable: no restated diff and no chat transcript. Apply `Output redaction`.
