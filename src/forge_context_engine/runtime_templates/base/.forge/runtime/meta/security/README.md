# Security Reference Data

Checklists used by `security-scan` and by security-focused `review`. Reference data only: Forge modes and policy win on any conflict.

| Path | Source | Version | License | Changes |
|---|---|---|---|---|
| `branch-review.md` | `anthropics/claude-code-security-review`, `.claude/commands/security-review.md` | commit `a0362462011c6751cb518d56f8343738fa10e960` | MIT | Tool-specific diff commands replaced; Forge usage notes added at the top |
| `scan-workflow.md`, `references/` | `github/awesome-copilot`, `skills/security-review/` | commit `72b50b3a8e3730d0d4f715cb8202740894414f74` | MIT | None |
| `asvs/` | `OWASP/ASVS` | 5.0.0 | CC BY-SA 4.0 | Levels 1 and 2 only, split by chapter, V17 WebRTC left out |
| `owasp-top10.md` | OWASP Top 10:2025, API Security Top 10:2023, MASVS | See file | IDs and names from OWASP (CC BY-SA 4.0); same license for this file | Check text written for Forge |
| `ai-attacker.md` | Forge, with public reports, NIST SP 800-207, and CIS as references | 2026-12-26 | Same as Forge | Original |
| `baseline-template.md` | Forge | 2026-12-26 | Same as Forge | Original; filled copies live in `.forge/context/` |

License texts are in `licenses/`. Keep them with these files. Changed copies of `asvs/` must stay under CC BY-SA 4.0.

ASVS level 3 is not included. Consider it separately for high-value systems.
