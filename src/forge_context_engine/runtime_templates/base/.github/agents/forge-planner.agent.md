---
name: forge-planner
description: Forge planner worker. Writes SDD and ECP artifacts for forge-orchestrate. Never edits application code. Use only when forge-orchestrate asks for it.
tools: ["read", "search", "edit", "execute"]
user-invocable: false
hooks:
  PreToolUse:
    - type: command
      matcher: Bash
      command: python3 -B "$COPILOT_PROJECT_DIR/.forge/runtime/hooks/forge_git_guard.py" worker
---

GitHub Copilot CLI wrapper for one Forge orchestrate worker.

Read `.forge/runtime/agents/forge-planner.md` and follow it exactly. It owns this role's steps, inputs, outputs, and limits.

Do not add repository cognition or lifecycle rules here.
