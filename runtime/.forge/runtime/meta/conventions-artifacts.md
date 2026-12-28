---
id: meta.conventions-artifacts
title: Artifact Names And Tech Debt Log
type: meta
status: confirmed
confidence: high
source: human
evidence:
  - { type: doc, ref: ../../../../specs/artifact-lifecycle.md }
owner: forge-context-engine
updated: 2026-12-28
---

# Artifact Names And Tech Debt Log

## Run folder

Every saved artifact of one request lives in one folder, with fixed file names:

```text
.forge/generated/runs/2026-12-28-pay-123-transfer-timeout/
  plan.md        SDD (planner)
  ecp.md         ECP (planner)
  execution.md   execution report (executor)
  test.md        test report (tester)
  review.md      review (reviewer text, saved by the orchestrator or the review mode)
  security.md    security review, only when a security reviewer ran
  run.md         orchestration report (orchestrator)
```

- Folder name: `<YYYY-MM-DD>-<slug>`. The date is the day the run starts and never changes.
- Slug: lowercase kebab-case, at most 40 characters: the ticket when there is one, then 2 to 4 words about the goal, for example `pay-123-transfer-timeout` or `remove-dead-code`. No stop words, no type word (`feature`, `fix`), and no suffixes such as `-v2`, `-new`, `-final`, `-2`.
- Set the folder once, before the first file. In `forge-orchestrate` the orchestrator sets it in preflight and passes it to every worker as `run_dir`; workers never build a name. A branch rename after Gate 1 does not rename the folder.
- Outside `forge-orchestrate`: a mode that continues from a saved artifact writes into that artifact's folder. A new request makes a new folder.
- Before making a folder, run `ls .forge/generated/runs/`. A folder for the same request (same ticket, or the same goal in other words) is reused. Another request with the same name gets other goal words, never a number.
- A fix round overwrites `execution.md`, `test.md`, `review.md`, and `security.md`. The round history stays in the `Review rounds` table of `run.md`.
- `ai-readiness` writes `report.md` and `roadmap.md` in a run folder named `<YYYY-MM-DD>-ai-readiness`.
- Never write any other file into a run folder, and never write Forge artifacts outside `.forge/generated/runs/`, except: `.forge/generated/security-scan/<YYYY-MM-DD>/` (`index.md` plus one `<part>.md` per part), `.forge/generated/run-log.md`, and `.forge/generated/forge-feedback.md`.
- Files in the older layout (`plans/`, `ecp/`, `reports/`, `reviews/`) are still read when a human names them. Write new files only in the layout above.

## Tech debt log

A committed list of problems that agents saw in the code they worked on and did not fix. Path: `artifacts.tech_debt_file` in `.forge/forge.config.yaml`, default `docs/tech-debt.md`. It is outside `.forge/` so that it reaches the team when `.forge/` is gitignored.

Section that the executor and every reviewer write at the end of their report, always, also when it is empty:

```markdown
## Tech debt
| Severity | Category | Location | Problem | Impact | Suggested fix |
|---|---|---|---|---|---|
| high | reliability | payment/client.go:42 | HTTP client has no timeout | A slow provider can hang the request | Set `Timeout` from config |
Resolved: TD-004
```
- Write `none` under the heading when there is nothing. `Resolved:` lists IDs from the log that this change fixes; leave the line out when there are none.
- Only problems in files the change touches or the review reads. Not style nits, not ideas for new features, and not findings that block this change: those are review findings.

Severity (no `critical`: a problem that must be fixed now is a blocking review finding, not debt):

| Severity | Use when | Example |
|---|---|---|
| `high` | Can cause an incident, wrong data, or a security hole when the code is used or changed | HTTP client without timeout; no rate limit on a public endpoint |
| `medium` | Slows down changes or keeps causing small bugs | Same logic copied in 3 handlers; test with real time and sleeps |
| `low` | Readability only | Misleading name; dead branch |

Category: `reliability`, `performance`, `security`, `maintainability`, or `testing`.

`security` rows name the weakness class, the location, and the fix, never how to exploit it: no payloads, steps, or affected accounts. Write "missing ownership check" or "no rate limit", not a request that reads another user's data. A weakness that is exploitable today is a blocking review finding, never debt.

Log file format, created with this header when missing:

```markdown
# Tech Debt

Problems found by Forge runs in code they touched, `high` first. Close an item by fixing it and setting its status to `resolved`.

| ID | Severity | Category | Location | Problem | Impact | Suggested fix | Found | Status |
|---|---|---|---|---|---|---|---|---|
| TD-001 | high | reliability | payment/client.go:42 | HTTP client has no timeout | A slow provider can hang the request | Set `Timeout` from config | 2026-12-28 fix/PAY-123-transfer-timeout | open |
```

Merge rules (the orchestrator in `forge-orchestrate`, or the mode itself when it runs alone):
1. Read the log. Skip a new row whose file and problem match an `open` row, even when the line number or wording differs; keep the higher severity of the two.
2. Give each new row the next free `TD-<nnn>` number. `Found` is the date and the branch.
3. Set the status of every `Resolved:` ID to `resolved (<YYYY-MM-DD>)`. Never delete a row.
4. Keep the table sorted: `open` rows by severity (`high`, `medium`, `low`), then by ID; `resolved` rows last.
5. Before saving, check the rows against `Output redaction` in `.forge/adapter.md`, and check every `security` row against the rule above.
