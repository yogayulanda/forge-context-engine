# Forge Shared Skills

Forge skills are reusable invocation layers for Forge modes.

They make Forge workflows easier to invoke from Claude, Codex, GitHub Copilot, Cursor, and future AI tools while keeping repository cognition in `.forge/context`.

## Philosophy

Skills are:
- Shared mode entrypoints.
- Lightweight loading and output prompts.
- Tool-neutral invocation contracts.
- Thin wrappers around Forge lifecycle behavior.

Skills are not:
- Cognition sources.
- Adapters.
- Runtime systems.
- Orchestration units.
- Memory stores.
- Execution platforms.

`.forge/context` remains the source of truth for repository intelligence, lifecycle semantics, governance rules, artifact boundaries, and mode-owned behavior.

## Final Core Skills

| Mode | Skill |
|---|---|
| `init` | `forge-init` |
| `ask` | `forge-ask` |
| `plan` | `forge-plan` |
| `implementation` | `forge-implementation` |
| `execute` | `forge-execute` |
| `review` | `forge-review` |
| `ai-readiness` | `forge-ai-readiness` |
| `verify-context` | `forge-verify-context` |
| `update-context` | `forge-update-context` |
| `orchestrate` | `forge-orchestrate` |

`forge-security-scan` is scenario guidance for a read-only security scan of existing code. It is not a core mode.

`forge-learn` is scenario guidance that turns repeated problems into rules the human approves. It is not a core mode.

Scenario compatibility skills such as `forge-test`, `forge-incident`, and `forge-refactor` route into the core lifecycle. They are not core modes.

## Loading

Each skill must:
- Read `.forge/forge.config.yaml` first.
- Apply `run.interaction`, `run.output`, `run.output_detail`, `run.write_behavior`, and `run.failure_behavior`.
- Load the matching `.forge/runtime/modes/<mode>.md`.
- Load `.forge/runtime/meta/conventions-context.md` when the mode writes or checks `.forge/context`.
- Open `.forge/runtime/meta/conventions.md` only when the mode file leaves a rule unclear.
- Load only task-relevant scoped context.

Skills must not broad-load `.forge/context` by default.

## Boundary

Adapters reference skills. Skills invoke Forge modes. Forge context remains authoritative.

```text
tool syntax -> tool UX layer -> adapter -> shared skill -> .forge/context mode -> scoped repository evidence
```

Skills may reduce invocation friction. They must not add autonomous chaining, schedulers, DAGs, CI/CD behavior, deploy logic, agent loops, persistent memory, or hidden execution state. The only exception is `forge-orchestrate`, which sequences worker agents for one human-invoked request within `.forge/runtime/modes/orchestrate.md`.
