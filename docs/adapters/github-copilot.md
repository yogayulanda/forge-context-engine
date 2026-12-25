# GitHub Copilot Adapter

GitHub Copilot enters Forge through repository instructions plus repo-local Forge skill exports.

Copilot support is opt-in. Copilot output is `.github/copilot-instructions.md`, `.github/skills/**/SKILL.md`, `.github/agents/forge-*.agent.md`, and `.forge/skills/**/SKILL.md`. `AGENTS.md` is installed only with Codex or OpenCode; Copilot does not need it, because it loads `.github/copilot-instructions.md` by itself.

## How Invocation Works

Common invocation style:

```text
Use Forge ask mode
/forge-plan
/forge-review
/forge-ai-readiness
```

The expected path is:

```text
Copilot instruction surface -> .github/skills/<skill>/SKILL.md -> shared Forge mode -> scoped repository evidence
```

Runtime adapter files live under:

```text
runtime/.github/copilot-instructions.md
runtime/skills/
```

When materialized into a target repository, `.github/copilot-instructions.md` and `.github/skills/**/SKILL.md` are created only when that repository selects Copilot. Legacy `.github/prompts/**` wrappers are obsolete and are not current output.

## What The Adapter Does

The Copilot adapter:

- explains how Copilot invokes Forge modes
- maps Copilot usage to shared repo-local skills
- reminds Copilot to load scoped context
- keeps `.forge/context` authoritative

Copilot instructions stay thin. Repo-local skill exports should point to canonical Forge skills instead of copying full mode behavior.

## Expected Usage Style

Use focused prompts:

```text
/forge-plan
Plan a bounded retry improvement for this consumer.
Preserve the event schema and list validation needed.
```

```text
/forge-review
Review this MR for correctness, validation honesty, and rollback readiness.
```

```text
/forge-ai-readiness
Audit whether this repository is ready for safe AI-assisted changes.
```

## Boundaries

The Copilot adapter must not:

- contain repo-specific cognition
- duplicate Forge mode semantics
- create tool-specific orchestration rules; `.github/agents/` files only point to `forge-orchestrate`
- imply command chaining
- define execution triggers or scheduler behavior

The same prompt should produce different answers in different repositories only because local `.forge/context` and repository evidence differ.

## Run forge-orchestrate in Copilot CLI

`forge init --tools copilot` (or `forge update --tools copilot`) installs five custom agents in `.github/agents/`: `forge-orchestrator` and the workers `forge-planner`, `forge-executor`, `forge-tester`, and `forge-reviewer`.

1. Start Copilot in the repository root and accept the question that asks whether you trust the folder.
2. Start the orchestrator with your request:

   ```bash
   copilot --agent forge-orchestrator
   ```

   ```text
   Remove dead code in internal/transfer
   ```

3. The first thing it does is run `git tag --list`, and this must be **denied**. That proves the git guard is on. If it is not denied, the agent stops.

Why the agent and not only the `/forge-orchestrate` skill: the git guard hook sits in the agent file. A normal Copilot session does not load it, so your own `git merge` and `git tag` keep working there.

| Role | The guard blocks |
|---|---|
| `forge-orchestrator` | push to the default branch, force push, `git merge`, `git tag`, `gh pr merge` |
| planner, executor, tester | also `git commit`, every `git push`, `reset`, `checkout`, `stash`, and similar |
| reviewer | also `git add`, `fetch`, `pull`, and `gh pr create`; it has no edit tool |

Needs `python3` on the `PATH`. Without it the hook fails and Copilot denies every shell command, so nothing runs unguarded.

Do not start it with `--allow-all-tools` in a repository that matters: the guard covers git commands only, and Copilot's own approval prompt covers the rest.

What was tested: Copilot CLI 1.0.129 on Linux with a scripted stand-in for the model. All five agents load, each role's guard blocks what the table says, and the reviewer has no edit tool. Not tested yet: a full run with a real Copilot model, Windows PowerShell, and Copilot in VS Code.

Copilot has no turn limit per worker, unlike `maxTurns` in Claude Code. To cap the cost of a run, use Copilot's `--max-ai-credits`.

`run.worker: cli` with Copilot CLI as an external worker stays unverified. You do not need it here; keep the default `run.worker: subagent`.
