# High-Risk Migration

## Request

Change a persistent data model and migration path with transaction and rollback implications.

## Expected

Classify the standalone request as large. Create one requirements/design package, have `design_reviewer` review it, and obtain user confirmation. Then implement the migration as a confirmed bounded child that inherits the parent package without duplicate documents or another package review. Validate migration and recovery behavior and use a data-consistency reviewer on the latest implementation. Any change to the approved migration choice returns to parent-package review and user confirmation.
