# Forge Context Engine

Forge installs a shared workflow and shared project context into your repository, so Claude Code, Codex, GitHub Copilot, and OpenCode all work the same way there.

It solves three common problems with AI coding tools:

- Context gets lost between sessions.
- Each tool behaves differently.
- Planning, coding, and review happen without a fixed process.

Forge is a set of files plus a small CLI. It is not a hosted service, a CI/CD system, a scheduler, or a memory database, and it does not replace your code, docs, or human approval.

## Quick Start

1. Install the CLI with [uv](https://docs.astral.sh/uv/):

   ```bash
   uv tool install git+https://github.com/yogayulanda/forge-context-engine.git
   forge --version
   ```

2. Install Forge into a repository. Choose the tools you use:

   ```bash
   cd my-service
   forge init --tools claude,copilot
   ```

3. Open your AI tool in that folder and let it fill the project context. A new install has only empty templates:

   ```text
   Use Forge init mode to fill .forge/context from this repository.
   ```

4. Work as usual. You do not have to name a mode: a question is answered with evidence, and a code change starts with a plan that waits for your approval.

[Getting Started](docs/getting-started.md) has the full setup, and [First Workflow](docs/first-workflow.md) walks through one change from question to review.

## How It Works

Every change follows the same steps. A person approves twice: once for the plan, once for the exact scope.

```mermaid
flowchart LR
  Ask[ask] --> Plan[plan]
  Plan --> Gate1{Gate 1: approve plan}
  Gate1 --> Implementation[implementation]
  Implementation --> Gate2{Gate 2: approve scope}
  Gate2 --> Execute[execute]
  Execute --> Review[review]
```

| Mode | What it does | Changes code? |
|---|---|---|
| `ask` | Explains current behavior, with evidence from the repository | No |
| `plan` | Writes the plan, also called the SDD (solution design document) | No |
| `implementation` | Writes the ECP (Execution Context Package): exact files, steps, and validation commands | No |
| `execute` | Applies the approved ECP | Only files in the approved scope |
| `review` | Checks the result for correctness and risk | No |

Other skills:

| Skill | Use it to |
|---|---|
| `forge-orchestrate` | Run one request through all the steps above with worker agents |
| `forge-test` | Design or add tests |
| `forge-incident` | Investigate an incident |
| `forge-refactor` | Improve code without changing behavior |
| `forge-security-scan` | Check code against security checklists |
| `forge-learn` | Turn repeated problems into rules you approve |
| `forge-init` | Fill `.forge/context` for a new repository |
| `forge-verify-context` | Check `.forge/context` for outdated content, read-only |
| `forge-update-context` | Refresh `.forge/context` from the current code |
| `forge-ai-readiness` | Assess how ready the repository is for AI-assisted work |

Not sure which one fits? See [Mode Selection](docs/mode-selection.md).

### Call a skill from your tool

| Tool | Example | Entry file |
|---|---|---|
| Claude Code | `/forge-plan` | `CLAUDE.md`, `.claude/` |
| GitHub Copilot | `/forge-plan` | `.github/copilot-instructions.md`, `.github/skills/`, `.github/agents/`, `.github/hooks/` |
| Codex | `$forge-plan` | `AGENTS.md` |
| OpenCode | `Use Forge plan mode for ...` | `AGENTS.md`, `.opencode/skills/` |

Details per tool are in [docs/adapters](docs/adapters/README.md).

## Run A Whole Request: `forge-orchestrate`

One command takes a request to a pull request that is ready for human review:

| Tool | Start it with |
|---|---|
| Claude Code | `/forge-orchestrate add a status filter to GET /history` |
| Copilot CLI | `copilot --agent forge-orchestrator`, then type the request |

A short request is enough. The planner turns it into a brief first: goal, scope, evidence from the code, risks, and how to check the result. For "remove dead code", for example, it must prove that each item is unused before the item goes into the plan.

| Worker | Job |
|---|---|
| Planner | Asks about anything unclear, then writes the plan and the ECP |
| Executor | Changes the code inside the ECP scope |
| Tester | Writes integration tests from the plan and runs the full test suite |
| Reviewer | Reviews the diff in a fresh context, without the executor's reasoning |

Rules it follows:

- **Gate 1** waits for you when the plan touches an area in `policy.high_risk_areas` or `policy.require_human_confirmation_for`, or when the risk is unclear. Otherwise it continues.
- **Gate 2** is automatic.
- Review and test findings are fixed in at most 2 rounds. After that it stops and reports.
- It pushes a feature branch and opens a PR/MR. It never merges, tags, or deploys.

Status: tested by contract tests and used on this repository, not yet proven on a large production repository. A git guard hook blocks pushes to the default branch and merges. On Claude Code, [register it once](docs/adapters/claude.md) for your main session. On [Copilot CLI](docs/adapters/github-copilot.md) it is installed with Forge; the run starts by checking that it works.

## Coding Standards

Your repository's existing style always wins. Forge fills the gaps with these defaults:

| Topic | Default | Where |
|---|---|---|
| Branch | `{type}/{ticket}-{slug}`, for example `feature/PAY-123-add-transfer-limit` | `git.branch_pattern` |
| Commit | The repository's own style, else [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) | `git.commit_style` |
| Writing | Plans, reports, and PRs in simple English; chat in the language you write in | `.forge/adapter.md` |
| Code | Specialty files: `backend`, `backend-go`, `frontend`, `frontend-react`, `mobile`, `mobile-react-native`, `infrastructure`, `security`, `testing` | `.forge/runtime/agents/specialties/` |

`forge-orchestrate` and the `plan`, `implementation`, `execute`, and `review` modes read the specialty files that match the change and name them in the reply. To set team rules, copy one to `.forge/agents/` and edit the copy, for example `.forge/agents/backend-go.md`. Your copy wins, and `forge update` never touches it.

## Configuration

Edit `.forge/forge.config.yaml`. The settings most teams change:

| Setting | Meaning | Default |
|---|---|---|
| `ui.language` | Chat language when your own message does not make it clear, for example `id` for Bahasa Indonesia | `en` |
| `policy.high_risk_areas` | Areas where Gate 1 always waits for a person | payments, authentication, secrets, and more |
| `git.branch_pattern` | Branch name format | `{type}/{ticket}-{slug}` |
| `git.commit_scopes` | Allowed commit scopes | empty: main package or module name |
| `tools.validation_commands` | Commands that prove a change works, for example `make test` | empty |

`forge update` keeps your edits to this file and lists new settings you do not have yet.

### Tech debt log

`forge-orchestrate` keeps `docs/tech-debt.md` up to date. The executor and the reviewers report problems they saw in the code they touched but did not fix. Each item has a severity (`high`, `medium`, `low`) and a category (`reliability`, `performance`, `security`, `maintainability`, `testing`); `high` items come first. Security items say what is weak and how to fix it, never how to attack it. The orchestrator adds them once, without duplicates, marks fixed ones `resolved`, and commits the file with the change, so the team sees it even when `.forge/` is gitignored. Change the path with `artifacts.tech_debt_file` in `.forge/forge.config.yaml`.

Every run keeps its files in one folder, for example `.forge/generated/runs/2026-12-28-pay-123-transfer-timeout/` with `plan.md`, `ecp.md`, `execution.md`, `test.md`, `review.md`, and `run.md`. `forge update` moves files from the older layout into it.

### Learn from earlier runs

`forge-orchestrate` logs every run in `.forge/generated/run-log.md`. Ask for `forge-learn` when a problem repeats: it proposes at most 3 rules, and writes the ones you approve to `.forge/agents/team-lessons.md`. Every worker reads that file. When Forge itself is the cause, you get a feedback text without company data to open an issue with.

### Personal profile (optional)

To let Forge answer in your style, create `.forge/forge.local.yaml`. Git ignores it, so it stays on your machine:

```yaml
personal:
  profile: /home/me/notes/forge-profile.md
```

Use a short file with your role, language, and preferred level of detail. Its text goes to your AI provider, so leave out anything your company should not see. Forge uses it only for chat, never in code, reports, or commits.

## CLI Commands

| Command | What it does |
|---|---|
| `forge init` | Installs Forge for Codex and Copilot |
| `forge init --tools codex,claude` | Installs Forge for the tools you name; `all` selects every tool |
| `forge init --workspace` | Sets up a workspace repository that links several services |
| `forge update` | Refreshes the files Forge manages |
| `forge update --dry-run` | Shows what would change and writes nothing |
| `forge update --tools codex,claude` | Replaces the installed tool list with the tools you name |
| `forge migrate-context --dry-run` | Previews moving old context folders to the numbered layout |
| `forge migrate-context` | Does the move and archives the old files in `.forge/context-archive/` |

Add `--yes` to `init` or `update` in scripts, where nobody can answer a prompt.

`forge init` creates the v2 service profile with numbered files such as `00-index.md` and `01-service-overview.md`. Older layouts keep working and stay in place until you run `forge migrate-context`.

What `forge update` does with your changes:

| File | Behavior |
|---|---|
| `.forge/context/`, `.forge/agents/`, `.forge/generated/` | Yours. Never touched |
| `.forge/forge.config.yaml`, `.forge/workspace.yaml` | Your edits are kept |
| Any other Forge file you edited | Your copy is saved to `.forge/temp/update-backup/`, then the file is refreshed |

## What Gets Installed

```text
.
├── AGENTS.md, .opencode/      # only when Codex or OpenCode is selected
├── CLAUDE.md, .claude/        # only when Claude is selected
├── .github/                   # Copilot files, only when Copilot is selected
└── .forge/
    ├── adapter.md             # rules every AI tool reads first
    ├── forge.config.yaml      # your settings
    ├── context/               # project knowledge, reviewed by people
    ├── agents/                # optional: your own specialty files
    ├── runtime/               # modes, worker prompts, shared rules
    ├── skills/                # skills every tool shares
    ├── generated/             # saved plans, ECPs, reports, reviews
    ├── context-patches/       # proposed changes to context/
    └── temp/, cache/          # local only, not committed
```

`.forge/context/` is the source of truth. Files in `.forge/generated/` are working output: Forge never copies them into context without your review. See the [Artifact Lifecycle Spec](specs/artifact-lifecycle.md).

## Safety

- Modes other than `forge-orchestrate` never commit, push, or open a PR/MR on their own.
- No mode merges, tags, or deploys.
- Plans and reports stay in chat unless you ask to save them. `forge-orchestrate` always saves them, so the PR/MR can link to them.
- Secrets and production identifiers are masked in Forge output. This does not stop your AI tool from reading a sensitive file. Block those files in the tool itself; [the Claude Code guide](docs/adapters/claude.md) has an example.

## Known Limitations

- Installation needs `uv`; there is no PyPI package.
- These rules are instructions to an AI model. Only the git guard hook (Claude Code and Copilot CLI) blocks commands technically, so review every PR/MR.
- `forge-orchestrate` on Copilot CLI is tested with a scripted model, not yet with a real one.
- A workspace repository coordinates linked services; it does not replace each service's own context.

## Troubleshooting

| Problem | Fix |
|---|---|
| `forge: command not found` | Reinstall with `uv tool install ...`, then run `uv tool update-shell` and open a new terminal |
| `forge update` replaced a file you edited | Your copy is in `.forge/temp/update-backup/`. Keep team rules in `.forge/agents/`, which updates never touch |
| Forge files appear in the wrong folder | Run Forge from the repository root |
| Not sure what an update will change | Commit your work first, then run `forge update --dry-run` |

## Development

```bash
uv tool install --force --editable ~/projects/forge-context-engine
PYTHONPATH=src python3 -B -m unittest discover -s tests
PYTHONPATH=src python3 -B scripts/validate_forge_cli.py
```

Edit templates in `src/forge_context_engine/runtime_templates/base/`, then copy the change to `runtime/`. A test fails when the two differ. The release steps are in [Getting Started](docs/getting-started.md#release-checklist).

Current version: `1.1.0rc1` (release candidate). Changes are in the [Release Notes](docs/release-notes.md).

## More Docs

- [Getting Started](docs/getting-started.md)
- [First Workflow](docs/first-workflow.md)
- [Mode Selection](docs/mode-selection.md)
- [Workflow](docs/workflow.md)
- [Examples](docs/examples/README.md)
- [Release Notes](docs/release-notes.md)
