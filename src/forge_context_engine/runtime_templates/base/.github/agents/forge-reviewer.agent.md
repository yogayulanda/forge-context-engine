---
name: forge-reviewer
description: Forge reviewer worker. Reviews the diff in a fresh context and returns a verdict. Never edits code. Use only when forge-orchestrate asks for it.
tools: ["read", "search", "execute"]
user-invocable: false
hooks:
  PreToolUse:
    - type: command
      matcher: Bash
      command: python3 -B "$COPILOT_PROJECT_DIR/.forge/runtime/hooks/forge_git_guard.py" read_only
---

GitHub Copilot CLI wrapper for one Forge orchestrate worker.

Read `.forge/runtime/agents/forge-reviewer.md` and follow it exactly. It owns this role's steps, inputs, outputs, and limits.

Do not add repository cognition or lifecycle rules here.
