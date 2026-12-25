# forge-refactor

## Purpose
Scenario compatibility skill for behavior-preserving cleanup.

## Load
Read `.forge/forge.config.yaml` first. Apply its `run.*` settings. Read `.forge/runtime/modes/refactor.md` as scenario guidance. Open `.forge/runtime/meta/conventions.md` only when the mode file leaves a rule unclear.

## Invocation
Use only when the user asks for bounded refactor work or an older prompt invokes `forge-refactor`.

## Focus
Route refactor work through `plan`, `implementation`, `execute`, and `review`; preserve behavior; classify risk; require plan/ECP approval for high-risk work.

## Output
Return scenario guidance, risk classification, evidence needed for behavior preservation, and recommended next core mode.

## Do NOT
Do not present refactor as a core lifecycle mode, hide behavior changes, perform architecture rewrites, or apply unapproved cleanup.
