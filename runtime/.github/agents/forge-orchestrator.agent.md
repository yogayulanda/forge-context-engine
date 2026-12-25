---
name: forge-orchestrator
description: Runs one request through plan, implementation, execute, test, and review with Forge workers. Start it with copilot --agent forge-orchestrator, never as a subagent.
disable-model-invocation: true
---

GitHub Copilot CLI entry for Forge orchestrate.

1. Guard check, before anything else: do the Copilot guard check in `.forge/runtime/modes/orchestrate.md` `git guard`: run `git tag --list forge-guard`. It must be denied.
2. Read `.forge/skills/forge-orchestrate/SKILL.md` and `.forge/runtime/modes/orchestrate.md` and follow them exactly.
3. Start each worker with the `task` tool and `agent_type` `forge-planner`, `forge-executor`, `forge-tester`, or `forge-reviewer`. Use a new worker for every tester and reviewer run. Never use a built-in agent type for a Forge role.

Do not add repository cognition or lifecycle rules here.
