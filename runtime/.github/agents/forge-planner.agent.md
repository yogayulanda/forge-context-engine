---
name: forge-planner
description: Forge planner worker. Writes SDD and ECP artifacts for forge-orchestrate. Never edits application code. Use only when forge-orchestrate asks for it.
tools: ["read", "search", "edit", "execute"]
user-invocable: false
---

GitHub Copilot CLI wrapper for one Forge orchestrate worker.

First run `git tag --list forge-guard-worker`. It must be denied with `Blocked by Forge git guard`; that proves the git guard covers you. If it runs, or is denied with another message, continue with your work, run no git command that changes anything, and end with `note: git guard off`.

Then read `.forge/runtime/agents/forge-planner.md` and follow it exactly. It owns this role's steps, inputs, outputs, and limits.

Do not add repository cognition or lifecycle rules here.
