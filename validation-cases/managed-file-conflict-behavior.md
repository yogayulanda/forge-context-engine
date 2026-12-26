# Managed File Conflict Behavior

| Field | Value |
|---|---|
| Pattern | `managed-file-conflict-behavior` |
| Lifecycle state | `benchmarked` |
| Coverage category | Safe update, conservative overwrite boundaries |
| Scope | Forge v0.4 update behavior |

---

## Expected Behavior

Managed root entrypoints:
- use Forge managed blocks
- update only the managed block when one already exists
- preserve surrounding user content

Managed non-entrypoint files:
- update only when current content still matches the manifest-tracked managed hash
- when the managed file was locally modified, save the edited copy under `.forge/temp/update-backup/`, refresh the file, and name the backup

## Incorrect Behaviors Forge Must Reject

- Overwrite of a modified managed file without a backup.
- Replacing user-authored root entrypoint content instead of appending/updating only the managed block.
- Treating `--yes` as permission to bypass unsafe overwrite boundaries.

## Regression Signals

This case regresses if `forge update` overwrites local managed-file edits without a named backup or if root entrypoints lose safe managed-block behavior.
