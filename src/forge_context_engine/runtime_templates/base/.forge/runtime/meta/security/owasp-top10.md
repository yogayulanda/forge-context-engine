# OWASP Top 10 Checklists

Short checks written for Forge. IDs and names come from OWASP; the check text is Forge's own summary. Use the linked OWASP page for detail. `ASVS` columns point to requirements in `asvs/`.

## OWASP Top 10:2025 (web and backend)

Source: https://owasp.org/Top10/2025/

| ID | Check in the repository | ASVS |
|---|---|---|
| A01 Broken Access Control | Every request checks role and data ownership on the server. SSRF: outbound targets come from an allowlist. | V8.2.1, V8.2.2, V1.3.6 |
| A02 Security Misconfiguration | No debug mode, default account, open CORS, or directory listing. Security headers are set. | V13.4.2, V3.4.2 |
| A03 Software Supply Chain Failures | Dependencies are pinned, known, and scanned. CI steps use fixed versions. | V15.1.2, V15.2.1 |
| A04 Cryptographic Failures | TLS on every hop, current algorithms, keys outside the code. | V12.3.1, V11.3.2, V13.3.1 |
| A05 Injection | Queries, commands, and templates use parameters. Output is encoded. | V1.2.4, V1.2.5, V1.2.1 |
| A06 Insecure Design | Money and state changes have documented limits, order, and duplicate protection. | V2.1.3, V2.3.1, V2.3.3 |
| A07 Authentication Failures | Login, OTP, and PIN resist guessing. Sessions and tokens expire and can be revoked. | V6.3.1, V7.3.1, V7.4.1 |
| A08 Software or Data Integrity Failures | Tokens, callbacks, and artifacts are verified before use. Untrusted data is not deserialized freely. | V9.1.1, V1.5.2 |
| A09 Security Logging & Alerting Failures | Security events are logged without secrets, and someone is alerted. | V16.2.1, V16.3.1, V16.3.2, V16.4.3 |
| A10 Mishandling of Exceptional Conditions | Errors deny access, roll back, and hide internals. Timeouts never count as success. | V16.5.1, V16.5.3, V2.3.3 |

## OWASP API Security Top 10:2023

Source: https://owasp.org/API-Security/editions/2023/en/0x11-t10/

| ID | Check in the repository | ASVS |
|---|---|---|
| API1 Broken Object Level Authorization | Changing an ID in the request cannot reach another customer's data. | V8.2.2 |
| API2 Broken Authentication | Every endpoint, internal ones included, verifies signature, expiry, and audience. | V9.1.1, V9.2.1, V9.2.3 |
| API3 Broken Object Property Level Authorization | Responses return only needed fields. Clients cannot set fields such as `role` or `status`. | V8.2.3, V15.3.1, V15.3.3 |
| API4 Unrestricted Resource Consumption | Limits exist for rate, body size, page size, and timeouts. | V2.4.1, V15.2.2 |
| API5 Broken Function Level Authorization | Admin and internal functions reject normal users and unlisted services. | V8.2.1 |
| API6 Unrestricted Access to Sensitive Business Flows | OTP, registration, transfer, and promo flows resist automation. | V2.4.1 |
| API7 Server Side Request Forgery | User input cannot choose the host, scheme, or port of an outbound call. | V1.3.6, V13.2.4 |
| API8 Security Misconfiguration | Same as A02, plus unused HTTP methods and verbose errors. | V13.4.2, V16.5.1 |
| API9 Improper Inventory Management | Every route is listed, owned, and in use. Old versions and test routes are removed. | V15.2.3 |
| API10 Unsafe Consumption of APIs | Partner and upstream responses are validated, time-limited, and never trusted blindly. | V13.2.4, V2.2.1 |

## Mobile repositories only: OWASP MASVS

Source: https://mas.owasp.org/MASVS/

| Group | Check in the repository |
|---|---|
| MASVS-STORAGE | No sensitive data in plain storage, logs, or backups. |
| MASVS-CRYPTO | Current algorithms; keys live in the platform keystore. |
| MASVS-AUTH | The server decides access. Sensitive actions ask for authentication again. |
| MASVS-NETWORK | TLS for all traffic; pinning for the app's own endpoints. |
| MASVS-PLATFORM | WebViews, deep links, and screens do not leak data. |
| MASVS-CODE | Supported OS version, forced update, no vulnerable libraries, validated input. |
| MASVS-RESILIENCE | Tamper, repackaging, and debugging checks. They slow an attacker; they do not replace server checks. |
| MASVS-PRIVACY | Minimum data and permissions. |

## Only when the service calls an AI model or agent

Use the official lists: [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/) and [OWASP Top 10 for Agentic Applications](https://genai.owasp.org/top-10-for-agentic-applications-2026/). At minimum, check that model output is treated as untrusted input, tools have the least access needed, and money or data changes need approval outside the model.
