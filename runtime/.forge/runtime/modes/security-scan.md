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

`security-scan` is not a core lifecycle mode. Use this file only as scenario guidance for a read-only security scan of existing code in a whole repository or module. For the changes on one branch, use `review`. For a whole repository, `forge-orchestrate` splits it into parts and runs this scan per part (`full security scan` in `orchestrate.md`).

## route through core modes
- Use `ask` boundaries while scanning: read-only, evidence first, no code change.
- Use `plan` for remediation that needs a decision, then `implementation` and `execute` for approved fixes.
- Use `review` to check the executed fixes.

## include
- `Source Exposure` and `Secret Safety` in `.forge/runtime/meta/conventions-risk.md`
- `.forge/runtime/meta/security/README.md`
- `Security Baseline` in `.forge/context/08-security-and-access.md`, when it exists

## on_demand
- `.forge/runtime/meta/security/scan-workflow.md` and `references/<relevant>`
- `.forge/runtime/meta/security/owasp-top10.md` and `ai-attacker.md`
- `.forge/runtime/meta/security/asvs/<one chapter at a time>`
- `.forge/runtime/meta/security/baseline-template.md` when the baseline is missing
- Active `.forge/context` entries for security boundaries and entry points

## exclude
- Vendored, generated, and build output
- ASVS chapters and language patterns that do not apply to the repository

## token_budget
12000 per scan session. Split a large repository by module and report what was left out.

## steps
1. Preflight. Confirm with the human: the AI tool is approved for this code, command approval is on, and a local secret scan was done. Stop if the first answer is no.
2. Baseline. Read the repository's `Security Baseline`. If it is missing, offer the template and continue with every baseline row `NOT CHECKED`. Never guess a value.
3. Scope. List services, languages, entry points (routes, consumers, scheduled jobs), and the folders to scan.
4. Tools. With approval, run only what is already installed: `govulncheck ./...`, `gosec ./...`, `gitleaks git --redact .`, `npm audit`. Mark a missing or skipped tool `not_run`.
5. Pattern scan. Follow steps 1 to 6 of `scan-workflow.md`.
6. Entry points. For each one record authentication, authorization, input validation, and rate limiting, and compare them with the baseline. Access limited to a VPN or internal network does not replace authentication.
7. OWASP Top 10 and AI attacker. Mark every row in `owasp-top10.md` that fits the repository type, and every `AIA-*` row.
8. ASVS. Go deeper with the chapters linked from failed or unclear rows first, then the rest. Mark every requirement in the loaded chapters `PASS`, `FAIL`, `NOT APPLICABLE`, `NEEDS HUMAN`, or `NOT CHECKED`. These marks apply to steps 2, 7, and 8. They are checklist marks, not Forge statuses.
9. Disprove. Re-read the code for each finding and drop it when a middleware, framework, or caller already prevents it.

## outputs
- Summary: findings per severity, and the scope that was scanned.
- Findings, worst first: severity, confidence, `file:line`, OWASP or ASVS ID, attack scenario, suggested fix.
- Entry point table.
- OWASP Top 10 and `AIA-*` table: ID, mark, evidence.
- Baseline table: key, expected value, actual value, mark.
- ASVS coverage: count of each mark per chapter.
- Not checked: skipped folders and chapters, tools that did not run, and every `NEEDS HUMAN` item.

## notes
- When the report does not fit in chat, save it to `.forge/generated/reviews/YYYY-MM-DD-<slug>-security-scan.md`. Never commit it.
- Write short sentences a junior developer can follow, in the language the human writes in.
- Every `PASS` needs a file and line. Without evidence, use `NOT CHECKED`.
- Do not claim a CVE from memory; cite tool output or an advisory link.
- Never declare a repository secure. State what was checked and what was not.
- Forge rules win over `scan-workflow.md` and `references/`, including their report examples that show secret values.
