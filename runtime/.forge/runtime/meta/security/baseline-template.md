# Security Baseline Template

Copy the section below into `.forge/context/08-security-and-access.md` and fill in the values. That file belongs to the repository; `forge update` does not overwrite it.

- Fill it only in a private repository. The values help an attacker.
- Write config key names, never secret values, internal hostnames, or personal email addresses.
- An empty value means `NOT CHECKED`. A scan never invents a value and never passes an empty row.

---

## Security Baseline

| Key | Meaning | Value |
|---|---|---|
| `auth.internal_required` | Internal endpoints need authentication | `<yes/no>` |
| `auth.exceptions` | Endpoints without authentication, with the reason | `<list>` |
| `auth.service_token_max_ttl` | Longest life of a service-to-service token | `<duration>` |
| `auth.mtls` | mTLS between services | `<required/planned/no>` |
| `access.caller_allowlist` | Each service lists the callers it accepts | `<yes/no>` |
| `rate_limit.scope` | Flows that need a limit | `<flows>` |
| `rate_limit.key` | What is counted, such as account, device, caller service | `<keys>` |
| `rate_limit.store` | Shared store for the counters | `<store>` |
| `rate_limit.values` | Limit per flow | `<flow: count/window>` |
| `rate_limit.on_store_failure` | Behavior when the store is down | `<deny/allow per flow>` |
| `audit.required_fields` | Fields in every security log entry | `<fields>` |
| `audit.forbidden_data` | Data that never appears in logs | `<data types>` |
| `alert.channel` | Alert channel, by role or key name | `<channel>` |
| `alert.critical_escalation` | Extra recipient for Critical | `<role>` |
| `alert.auto_block` | Temporary block and when it ends | `<rule and duration>` |
| `secret.delivery` | How secrets reach the service | `<method>` |
| `secret.separation` | Secrets differ per service and environment | `<yes/no>` |
| `code.quality_gate` | Required quality gate | `<gate>` |
| `code.max_cve_severity` | Highest CVE severity allowed | `<severity>` |
| `code.patch_deadline_known_exploited` | Deadline for known-exploited flaws | `<duration>` |
| `code.dead_code_allowed` | Dead code and unused endpoints allowed | `<yes/no>` |
| `platform.cis_owner` | Team that checks the CIS Benchmark | `<team>` |
