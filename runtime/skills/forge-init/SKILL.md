# forge-init

## Purpose
Create confirmed repository context and Forge config through bounded initialization.

## Load
Read `.forge/forge.config.yaml` if present. Apply its `run.*` settings. Read `.forge/runtime/modes/init.md` and `.forge/runtime/meta/conventions-context.md`. Open `.forge/runtime/meta/conventions.md` only when the mode file leaves a rule unclear.

## Invocation
Use when creating or refreshing the initial Forge repository context/config from repository evidence.

## Focus
Run a bounded repo scan, draft context/config, ask three-option ambiguity questions for important decisions, and require developer confirmation before finalizing important context.

## Output
Return init-mode status: `ready`, `blocked_by_decision`, or `needs_more_evidence`, plus affected context/config outputs.

## Do NOT
Do not dump the whole repository into context, silently decide important ambiguity, overwrite confirmed context without reviewable confirmation, or add orchestration/agent/runtime behavior.
