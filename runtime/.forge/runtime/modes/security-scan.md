---
id: scenario.security-scan
title: "Scenario Guidance: Security Scan"
type: scenario
status: confirmed
confidence: high
source: human
evidence: [{ type: doc, ref: ../../../../specs/mode-invocation.md }]
owner: forge-context-engine
updated: 2026-12-25
---

# Scenario Guidance: Security Scan

`security-scan` is not a core lifecycle mode. Use this file only as scenario guidance for a read-only security scan of existing code in a whole repository or module. For the changes on one branch, use `review`.

## route through core modes
- Use `ask` boundaries while scanning: read-only, evidence first, no code change.
- Use `plan` for remediation that needs a decision, then `implementation` and `execute` for approved fixes.
- Use `review` to check the executed fixes.

## include
- `Source Exposure` and `Secret Safety` in `.forge/runtime/meta/conventions-risk.md`
- `.forge/runtime/meta/security/README.md`

## on_demand
- `.forge/runtime/meta/security/scan-workflow.md` and `references/<relevant>`
- `.forge/runtime/meta/security/asvs/<one chapter at a time>`
- Active `.forge/context` entries for security boundaries and entry points

## exclude
- Vendored, generated, and build output
- ASVS chapters and language patterns that do not apply to the repository

## token_budget
12000 per scan session. Split a large repository by module and report what was left out.

## steps
1. Preflight. Confirm with the human: the AI tool is approved for this code, command approval is on, and a local secret scan was done. Stop if the first answer is no.
2. Scope. List services, languages, entry points (routes, consumers, scheduled jobs), and the folders to scan.
3. Tools. With approval, run only what is already installed: `govulncheck ./...`, `gosec ./...`, `gitleaks git --redact .`, `npm audit`. Mark a missing or skipped tool `not_run`.
4. Pattern scan. Follow steps 1 to 6 of `scan-workflow.md`.
5. Entry points. For each one record authentication, authorization, input validation, and rate limiting. Access limited to a VPN or internal network does not replace authentication.
6. ASVS. Mark every requirement in the loaded chapters `PASS`, `FAIL`, `NOT APPLICABLE`, `NEEDS HUMAN`, or `NOT CHECKED`. These are checklist marks, not Forge statuses.
7. Disprove. Re-read the code for each finding and drop it when a middleware, framework, or caller already prevents it.

## outputs
- Summary: findings per severity, and the scope that was scanned.
- Findings, worst first: severity, confidence, `file:line`, ASVS ID, attack scenario, suggested fix.
- Entry point table.
- ASVS coverage: count of each mark per chapter.
- Not checked: skipped folders and chapters, tools that did not run, and every `NEEDS HUMAN` item.

## notes
- Write short sentences a junior developer can follow, in `ui.language`.
- Every `PASS` needs a file and line. Without evidence, use `NOT CHECKED`.
- Do not claim a CVE from memory; cite tool output or an advisory link.
- Never declare a repository secure. State what was checked and what was not.
- Forge rules win over `scan-workflow.md` and `references/`, including their report examples that show secret values.
