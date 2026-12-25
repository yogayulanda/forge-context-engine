# forge-execute

## Purpose
Apply an approved ECP into code within explicit boundaries.

## Load
Read `.forge/forge.config.yaml` first. Apply its `run.*` settings. Read `.forge/runtime/modes/execute.md`. Load the approved ECP and only scoped repository context needed for execution. Open `.forge/runtime/meta/conventions.md` only when the mode file leaves a rule unclear.

## Invocation
Use only when the human has explicitly approved an ECP or a Quick Plan together with its execution, or when `forge-orchestrate` accepted the ECP at Gate 2 for the invoked request. ECP readiness alone is not execution approval.

## Focus
Modify only approved scope with minimal diffs. Run scoped per-task validation, fix ordinary in-scope failures when safe, run final validation, and stop on scope/domain/security/evidence/environment blockers.

## Output
Reply in chat by `Chat reply format` in `.forge/adapter.md`. The report itself has status, changed files, commands run, validation results, fixes made during execute, deviations from ECP, blocked items, risks, and next mode `review`.

## Do NOT
Do not redefine approved architecture, expand scope silently, ignore validation failure, commit, push, merge, deploy, change secrets, add schedulers, introduce CI/CD/deploy behavior, or start other workers. Under `forge-orchestrate`, commit and push belong to the orchestrator, not to execute.
