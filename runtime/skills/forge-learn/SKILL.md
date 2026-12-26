# forge-learn

## Purpose
Turn repeated problems from earlier Forge runs into at most 3 rules that the human approves.

## Load
Read `.forge/forge.config.yaml` first. Apply its `run.*` settings. Read `.forge/adapter.md`, then `.forge/runtime/modes/learn.md` as scenario guidance.

## Invocation
Use when the user asks to learn from earlier runs, to remember a lesson, or to improve how Forge works in this repository.

## Focus
Find causes that repeat, prefer a linter or test over a rule, and keep the rule list short.

## Output
Return at most 3 proposals with evidence, the numbers since the last time, and one reply that approves them.

## Do NOT
Do not write a rule before the human approves it, relax a gate or security check, edit application code or files under `.forge/runtime/`, send feedback anywhere, or put company data in Forge feedback.
