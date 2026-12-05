# 0.7.0

## Mod packages

- Added a Mods tab and CLI commands to export, preview, and stage whole-file mod packages with baseline and conflict checks.
- Staging detects stale previews and keeps separate backups for successive imports.
- Compatible ship stat edits now merge when two mod packages touch the same level file. Preview identifies conflicting ship fields.
- Ship-stat packages now merge with compatible structural level edits in either import order.
