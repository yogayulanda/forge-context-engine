# CLAUDE.md - Forge Claude Wrapper

Thin Claude-compatible entrypoint.

Read `.forge/adapter.md` and follow it. This applies to every request in this repository, also when the user does not mention Forge or name a mode: `Plain requests` in that file says which mode to use. Do not edit code before that.

`.forge/context/` is the active curated repository context.

Claude may receive Forge requests through natural prompts or `/forge-<mode>` slash commands when available. Resolve those invocations through `.forge/adapter.md`, `.forge/runtime/`, and the installed Forge skills.

Keep Claude-specific mechanics in `.claude/commands/` or clearly labeled `Target Tool Notes`.

Do not store repository cognition, lifecycle logic, validation policy, or artifact policy in this file.
