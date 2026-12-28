This folder stores Forge working artifacts. It is not active curated context.
Layout (rules in .forge/runtime/meta/conventions-artifacts.md):
- runs/<YYYY-MM-DD>-<slug>/  one folder per request: plan.md, ecp.md, execution.md, test.md, review.md, security.md, run.md
- security-scan/<YYYY-MM-DD>/  index.md plus one file per scanned part
- run-log.md, forge-feedback.md
Do not rely on generated artifacts as source of truth unless promoted into .forge/context/.
Proposed context changes belong in .forge/context-patches/.
