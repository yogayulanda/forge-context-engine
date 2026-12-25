# Automated And AI-Assisted Attackers

AI agents do not need a new class of bug. They find ordinary weaknesses faster, try more of them, and keep going without rest. These checks target that speed. IDs `AIA-*` are Forge's own, not an official standard.

Evidence behind this list (checked 2026-12-26):
- [Google Threat Intelligence, reported by Help Net Security](https://www.helpnetsecurity.com/2026/09/08/ai-agents-cyberattacks-automation-google-research/): agents used for scanning, credential theft, and troubleshooting.
- [Cloud Security Alliance note on the same report](https://labs.cloudsecurityalliance.org/research/csa-research-note-gtig-agentic-credential-harvesting-2026090/): includes IP rotation without constant human control.
- [CISA KEV analysis 2026](https://blueradius.io/research/cisa-kev-report-2026): shorter time between disclosure and known exploitation.

## Checks

`Code` means the repository can prove it. `Human` means another team or a runtime setting must confirm it; mark it `NEEDS HUMAN`.

| ID | What the attacker does | What must be true | Proof |
|---|---|---|---|
| AIA-01 | Rotates IP addresses | Rate limits count per account, device or session, and caller service, not only per IP. | Code |
| AIA-02 | Walks through thousands of IDs | Ownership is checked on every read. One identity reading many different records raises an alert. | Code + Human |
| AIA-03 | Compares responses to learn what exists | Login, OTP, and lookup answers look the same whether the account exists or not. | Code |
| AIA-04 | Uses a stolen credential within minutes | Service tokens are short-lived. Secrets differ per service and environment and can be rotated without a code change. | Code + Human |
| AIA-05 | Moves from one service to the next | Each service authenticates callers, uses a caller allowlist, limits outbound targets, and has least database rights. | Code + Human |
| AIA-06 | Repeats or races a transaction | Money requests need an idempotency key, atomic balance checks, and guarded state changes. | Code |
| AIA-07 | Turns a public fix into an exploit quickly | Dependencies are inventoried and scanned. The patch deadline for known-exploited flaws is written down and met. | Code + Human |
| AIA-08 | Maps every reachable route | Unused endpoints, debug routes, public API docs, and version details are removed. | Code |
| AIA-09 | Drops a web shell or changes files | Uploads are never executed. Containers run as non-root with a read-only filesystem where possible. | Code + Human |
| AIA-10 | Poisons packages or invents look-alikes | Lock files are committed. New packages are confirmed to exist, be the intended one, and be needed. CI actions use a commit SHA. | Code |
| AIA-11 | Hides instructions in files AI tools read | `AGENTS.md`, skills, prompts, and MCP settings are reviewed like code and hold no secrets. | Code |
| AIA-12 | Overloads a control to switch it off | When the limiter, auth, or fraud check is down, sensitive actions follow a written rule. Default: deny. | Code |
| AIA-13 | Works faster than people read alerts | Critical signals trigger a temporary block that expires. The block cannot be abused to lock out a real customer. | Code + Human |
| AIA-14 | Touches everything it finds | At least one decoy credential or record exists that no real process uses, and any use alerts. | Human |
| AIA-15 | Tricks a person | VPN, admin, repository, and CI accounts use phishing-resistant MFA. | Human |

## Zero Trust rules

Based on [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final). Network location, VPN included, never grants access. Check identity and permission on every request, give the least access for the shortest time, and design as if one service is already compromised.

## Server configuration

Use the [CIS Benchmark](https://www.cisecurity.org/cis-benchmarks) for the exact platform and version (operating system, web server, container, orchestrator, database). A repository scan cannot prove it, so mark it `NEEDS HUMAN` and name the owning team.

## Limits

These checks make an attack slower, louder, and less damaging. They do not make a system impossible to break. Confirm with a penetration test from two positions: the internet, and inside the VPN with a normal employee account.
