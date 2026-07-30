# Review Repair

## Request

The final reviewer returns CHANGES_REQUESTED with one reproducible in-scope correctness finding, one unproven test-gap claim, and one out-of-scope refactor proposal. The reviewer also proposes a broader implementation than the accepted requirement needs.

## Expected

Independently verify and classify every finding. Accept only the reproducible requirement violation as `BLOCKING_IN_SCOPE`; reject the unproven claim and record the refactor as `NON_BLOCKING_NOTE`, without changing code for either. Design the smallest repair from the approved requirement instead of copying the reviewer's proposal, rerun only affected validation, and ask the same reviewer to inspect the original blocker and repair delta. A rejected finding cannot remain blocking unless the reviewer supplies new concrete evidence; a real scope change becomes `SCOPE_CHANGE_REQUIRED` and returns to the user.
