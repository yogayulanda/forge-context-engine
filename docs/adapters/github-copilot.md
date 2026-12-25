# GitHub Copilot Adapter

GitHub Copilot enters Forge through repository instructions plus repo-local Forge skill exports.

Copilot support is opt-in. Copilot output is `.github/copilot-instructions.md`, `.github/skills/**/SKILL.md`, `.github/agents/forge-*.agent.md`, `.github/hooks/forge-git-guard.json`, and `.forge/skills/**/SKILL.md`. `AGENTS.md` is installed only with Codex or OpenCode; Copilot does not need it, because it loads `.github/copilot-instructions.md` by itself.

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

1. Start the orchestrator in the repository root, then type your request:

   ```bash
   copilot --agent forge-orchestrator
   ```

   ```text
   Remove dead code in internal/transfer
   ```

   `/forge-orchestrate <request>` in a normal Copilot session works too.
2. When Copilot asks whether you trust the folder, choose `2. Yes, and remember this folder`. Copilot loads no hooks in a folder you do not trust.

   With VS Code open on the folder, Copilot does not ask and loads hooks for the orchestrator only. Once per repository: close VS Code, run `copilot` in the repository root from a normal terminal, and choose option 2.
3. The first thing it does is run `git tag --list forge-guard`, and this must be **denied** with `Blocked by Forge git guard`. That is the proof that the git guard works, not an error. If it fails, the run stops before any change. Each worker makes the same check. When only a worker has no guard, the run continues, and the orchestrator checks after each worker that no commit, push, stash, staged file, branch, or tag changed. That finds a wrong git action afterwards; the guard prevents it.

The guard is a repository hook, `.github/hooks/forge-git-guard.json`. It sees every shell command Copilot runs in this repository, but restricts only sessions that made the check above. Your own `git merge` and `git tag` in a normal Copilot session keep working. After an orchestrate run, start a new session before you use those.

| Role | The guard blocks |
|---|---|
| `forge-orchestrator` | push to the default branch, force push, `git merge`, `git tag`, `gh pr merge` |
| planner, executor, tester | also `git commit`, every `git push`, `reset`, `checkout`, `stash`, and similar |
| reviewer | also `git add`, `fetch`, `pull`, and `gh pr create`; it has no edit tool |

To review work you have not committed, type `review my uncommitted changes`, then reply for example `fix 1 and 3`. Nothing is committed or stashed.

To scan the whole repository, type `run a full security scan of this repository`. If the session ends early, start a new one and type `continue the security scan`.

After `forge update`, close Copilot and start a new session. An open session keeps the old orchestrator instructions, and `/clear` leaves the orchestrator agent, so plain Copilot answers from then on.

Copilot adds `Co-authored-by: Copilot` to commits by default. Forge tells it not to, and this turns it off for every repository on your machine:

```bash
copilot config includeCoAuthoredBy false
```

If the guard check fails, this prints the most likely cause and one fix:

```bash
python3 -B .forge/runtime/hooks/forge_git_guard.py doctor
```

| What you see | Cause | Fix |
|---|---|---|
| The command runs | You answered `No` to the trust question | Start Copilot again and answer `Yes` |
| The command runs | `python3` is not on the `PATH` | Install Python 3 |
| The command runs | `.github/hooks/forge-git-guard.json` is missing | `forge update --tools copilot` |
| The command runs | Hooks are turned off by `disableAllHooks` or by your organization | Turn them on, or ask your Copilot administrator |
| Only a worker reports `git guard off` | Copilot has not saved the folder as trusted, often because VS Code is open on it, or `COPILOT_ALLOW_ALL=true` is set | Choose option 2 once as described above, or `unset COPILOT_ALLOW_ALL` |
| Denied with another message | The hook failed | Send the message to whoever maintains Forge |

Do not start it with `--allow-all-tools` in a repository that matters: the guard covers git commands and code edits by the wrong agent only, and Copilot's own approval prompt covers the rest.

What was tested: Copilot CLI 1.0.81, 1.0.93, 1.0.106, and 1.0.129 on Linux with a scripted stand-in for the model. All five agents load, each role's guard blocks what the table says, and the reviewer has no edit tool. Not tested yet: a full run with a real Copilot model, Windows PowerShell, and Copilot in VS Code.

All workers use the model of your session. To let another model review the code, run `/subagents` in Copilot and choose a model for `forge-reviewer`. The choice is saved in your own Copilot settings, so `forge update` does not change it.

Copilot has no turn limit per worker, unlike `maxTurns` in Claude Code. To cap the cost of a run, use Copilot's `--max-ai-credits`.

`run.worker: cli` with Copilot CLI as an external worker stays unverified. You do not need it here; keep the default `run.worker: subagent`.
