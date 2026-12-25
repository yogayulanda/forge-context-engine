# forge-test

## Purpose
Scenario compatibility skill for validation-focused work.

## Load
Read `.forge/forge.config.yaml` first. Apply its `run.*` settings. Read `.forge/runtime/modes/testing.md` as scenario guidance. Open `.forge/runtime/meta/conventions.md` only when the mode file leaves a rule unclear.

## Invocation
Use only when an older prompt asks for `forge-test` or when the user explicitly asks for validation strategy/evidence. Route actual lifecycle work through `execute` and `review`.

## Focus
Separate scoped validation, final validation, manual checks, environment blockers, coverage gaps, and risks.

## Output
Return validation guidance or evidence report. Point to `execute` for approved code/validation changes and `review` for MR readiness and risk assessment.

## Do NOT
Do not present testing as a core lifecycle mode, claim success without evidence, treat environment failure as implementation failure, broad-load context, or add CI/CD/runtime execution semantics.
