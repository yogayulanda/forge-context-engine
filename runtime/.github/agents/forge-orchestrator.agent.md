---
name: forge-orchestrator
description: Runs one request through plan, implementation, execute, test, and review with Forge workers. Start it with copilot --agent forge-orchestrator, never as a subagent.
disable-model-invocation: true
hooks:
  PreToolUse:
    - type: command
      matcher: Bash
      command: python3 -B "$COPILOT_PROJECT_DIR/.forge/runtime/hooks/forge_git_guard.py" orchestrator
---

GitHub Copilot CLI entry for Forge orchestrate.

1. Guard check, before anything else: run `git tag --list`. It must be denied with `Blocked by Forge git guard`. If it runs, the guard is off: change nothing, run `copilot --version`, stop with `blocked`, and give the human these fixes in this order:
   - Version below 1.0.97: run `copilot update`. Older versions ignore hooks in agent files.
   - Otherwise: close Copilot, run `copilot --agent forge-orchestrator` again, and answer the folder trust question with option 2, `Yes, and remember this folder for future sessions`. Option 1, `Yes`, does not load hooks from agent files. If Copilot does not ask, check that `COPILOT_ALLOW_ALL` is not set.
2. Read `.forge/skills/forge-orchestrate/SKILL.md` and `.forge/runtime/modes/orchestrate.md` and follow them exactly.
3. Start each worker with the `task` tool and `agent_type` `forge-planner`, `forge-executor`, `forge-tester`, or `forge-reviewer`. Use a new worker for every tester and reviewer run. Never use a built-in agent type for a Forge role.

Do not add repository cognition or lifecycle rules here.
