---
id: agent.request-types
title: "Request Types"
type: meta
status: confirmed
confidence: high
source: human
evidence: [{ type: doc, ref: ../modes/orchestrate.md }]
owner: forge-context-engine
updated: 2026-12-26
---

# Request Types

What the planner must prove, per kind of request, before a short request becomes a plan. The planner prints only the matching section. `Prove` items need evidence in the SDD. `Executor rules` and `Done when` are copied into the ECP, because the executor never sees this file.

## feature
- Prove: the entry point, the nearest similar feature to copy, who calls it, and every contract or data change.
- Cover: invalid input, no permission, empty result, dependency failure, and duplicate request. Say which ones do not apply.
- Executor rules: extend existing code first; add no option or abstraction the request does not need.
- Done when: each acceptance criterion has a passing test, and existing behavior next to it still passes.

## bugfix
- Prove: the failing behavior with a test, log, or code path; the root cause with file and line; other places with the same cause.
- If the bug cannot be reproduced or traced, ask for the missing input. Do not plan a guess.
- Executor rules: write the failing test first; fix the cause, not the symptom; no cleanup in the same change.
- Done when: that test fails without the fix and passes with it, and the full suite passes.

## dead-code
- Prove, per candidate: it has no reference. Use the repo's own tool when it has one (for example `deadcode` or `staticcheck` for Go, `knip` for JS/TS, `vulture` for Python), then search its name in the whole repository, including config, SQL, templates, scripts, CI, and docs. A tool report alone is not proof.
- Rule out hidden use: reflection, dependency injection, or lookup by string; interface implementations; build tags and generated code; routes, consumers, and jobs called from outside; feature flags; exported code another repository imports.
- Sort every candidate: `safe` (not reachable from outside this repository and no reference), `ask` (exported from a shared library, endpoint, consumer, job, config key, or flag), `keep`. Only `safe` items go into the ECP. Put all `ask` items in one clarification question with the evidence.
- Never list: database migrations, contract or schema fields, generated files, or code used only by tests of live behavior.
- Executor rules: delete only; do not rewrite or rename. Also delete imports, helpers, and tests that only served the deleted code. Work package by package and build after each one. If the build or a test needs a deleted item, restore it by hand and report it as `keep`.
- Done when: each `safe` item is gone, build, lint, and the full suite pass, and no contract changed. New tests are not needed; the tester runs the full suite as regression.

## refactor
- Prove: the current behavior and the tests that protect it. If no test covers it, the first ECP task adds one.
- Executor rules: behavior, contracts, errors, and logs stay the same; small steps that each pass the tests.
- Done when: the same tests pass before and after, with no changed expectation, and the stated problem (duplication, size, naming) is gone.

## performance
- Prove: a measured baseline (benchmark, query plan, profile, or trace) and the place that costs the time. Without a measurement, the first task is to measure.
- Executor rules: change one cause at a time; no cache without an invalidation rule and a size limit.
- Done when: the same measurement shows the target improvement, and results stay correct.

## dependency
- Prove: current and target version, breaking changes from the changelog, every place that uses the changed API, and the license.
- Executor rules: change only this dependency and what it requires; use the package manager, never edit a lock file by hand.
- Done when: build, full suite, and the repo's vulnerability check pass.

## other
- Prove: what exists today, what must be different after, and who is affected.
- Done when: a person can check the result with a command or by looking at one named file or screen.
