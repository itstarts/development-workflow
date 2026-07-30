# Review Contract

Load this reference only when a design or implementation review is required.

## When Review Is Required

- Before implementation: high-risk data, migration, permission, security, money, irreversible operation, concurrency, transaction, consistency, external production state, or another key design choice that applicable rules classify as high risk.
- After validation: any production-code change, unless a higher-priority rule explicitly permits an exemption.
- Exemption: pure documentation, formatting, comments, or deterministic mechanical changes with conclusive narrow checks.

For a large request, `design_reviewer` reviews the current requirements document and overall design document together as one package before user confirmation or child-request implementation. The review checks that user outcomes, scope, non-goals, acceptance criteria, design boundaries, validation, and proposed decomposition are complete, testable, and mutually consistent. Its verdict applies to that package version; a later material change to scope, acceptance, architecture, contracts, or decomposition requires the same reviewer to review the updated package again.

An `APPROVED` document verdict is technical review evidence, not user approval. The Main Agent must separately obtain the user's confirmation of the package and proposed child-request split before implementation begins.

A confirmed bounded child inherits the approved parent design, including any explicitly covered high-risk boundary. Do not repeat the document-package or design review merely because that child implements the covered migration, permission, data, concurrency, or consistency work. Keep the applicable high-risk validation and specialist final implementation review. A new or changed high-risk choice is a material parent-package change and must return to package review and user confirmation.

## Choose One Primary Reviewer

- `design_reviewer`: pre-implementation requirement and design review.
- `reviewer`: default final implementation review.
- `data_consistency_reviewer`: primary final reviewer when data, migration, transaction, lock, concurrency, idempotency, or recovery is the main risk.
- `visual_reviewer`: primary final reviewer for a visual-only change with an approved design and actual rendered evidence; add it after `reviewer` only when behavior and visual acceptance are both independently material.

Use a general read-only reviewer when a named role is unavailable. Reviewer unavailability does not permit self-approval.

## Review Packet

Send only what is needed:

1. current requirement summary and acceptance criteria;
2. approved design or implementation outline;
3. latest complete diff and relevant source paths;
4. validation commands, results, and coverage;
5. known limitations, existing failures, and explicit non-goals.

For a document-package review, send both complete current documents and identify any unresolved user decision. Do not review requirements and design in separate chains.

The reviewer inspects the actual repository and remains read-only. A real review requires an actual runtime Sub Agent result; shell output, Main Agent prose, or an ordinary worker result is not independent review.

## Verdict

Require exactly one final verdict:

- `APPROVED`: no in-scope blocking finding remains;
- `CHANGES_REQUESTED`: one or more evidence-backed, in-scope blockers remain;
- `BLOCKED`: required evidence, authority, environment, or a safe in-scope repair is unavailable.

Classify every finding as exactly one of:

- `BLOCKING_IN_SCOPE`: a defect that can be repaired inside the approved scope;
- `SCOPE_CHANGE_REQUIRED`: correction requires changed requirements, contracts, architecture, dependencies, or another user decision;
- `NON_BLOCKING_NOTE`: an optional observation that does not enter the repair loop.

A `BLOCKING_IN_SCOPE` finding must cite an approved requirement or current package acceptance criterion, existing contract, applicable rule, current regression, or concrete high-risk invariant. It states the location, impact, reproducible evidence, and required outcome. Style preferences, speculative hardening, optional refactors, future extensions, and unproven test gaps are `NON_BLOCKING_NOTE`. State the outcome that must be restored; do not prescribe an implementation unless no other safe in-scope repair exists.

## Repair Loop

After `CHANGES_REQUESTED`:

1. the Main Agent independently verifies each finding against the requirement, repository evidence, and current scope, then records whether it is accepted, rejected, or requires a user decision;
2. `CHANGES_REQUESTED` does not itself authorize a code change; fix only accepted `BLOCKING_IN_SCOPE` findings;
3. the reviewer's proposed implementation is non-binding; the Main Agent designs the smallest repair and gives a worker only the accepted problem, allowed scope, non-goals, required outcome, and validation;
4. rerun affected validation;
5. send the same reviewer the original blockers, latest repair delta, and new results, and ask it to inspect only those blockers and regressions introduced by the delta;
6. wait for the new verdict.

When the Main Agent rejects a finding with evidence, the reviewer may keep it blocking only by providing new concrete evidence; otherwise it must withdraw the finding or downgrade it to `NON_BLOCKING_NOTE`. Do not impose an arbitrary review-round limit. Stop at `APPROVED` or a real `BLOCKED` condition. Review does not authorize scope expansion or external operations.
