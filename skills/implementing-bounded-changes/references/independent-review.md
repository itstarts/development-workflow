# Independent Review

Use this reference only after the main Skill has determined that independent review is required. It governs the review handoff and convergence loop; it does not create a new review trigger, expand the approved scope, or replace validation.

## Prepare the Review

Ask one implementation-independent reviewer to inspect the latest complete diff after implementation, documentation updates, and focused validation. Require the reviewer to check correctness, regression risk, scope adherence, validation sufficiency, and documentation consistency. Do not require per-slice or per-task review for a bounded change.

The review input must contain the current scope, complete diff, affected validation results, relevant repository rules, and known limitations. Evidence must come from the actual runtime; a completion message alone does not prove the complete reviewer or file-read tool trace.

## Classify Findings

Classify every finding as `BLOCKING_IN_SCOPE`, `SCOPE_CHANGE_REQUIRED`, or `NON_BLOCKING_NOTE`.

- A `BLOCKING_IN_SCOPE` finding must cite approved acceptance, an existing contract, an applicable rule, a current regression, or a concrete high-risk correctness failure, then give the evidence and minimum in-scope fix.
- Use `SCOPE_CHANGE_REQUIRED` when resolution would expand the frozen scope.
- Use `NON_BLOCKING_NOTE` for optional improvement.

A priority label alone does not make a finding blocking. For an ordinary P2 recommendation without blocking evidence, record it as `NON_BLOCKING_NOTE` or `SCOPE_CHANGE_REQUIRED` and do not enter the automatic repair-and-review loop.

For every finding, report evidence, location, impact, scope effect, minimum action, and exactly one handling owner under a `处理对象` field. Its exact value is `builder`, `planner`, `user`, or `record-only`:

- `builder` owns an authorized implementation, test, or documentation correction.
- `planner` owns a planning artifact.
- `user` owns a required choice or expanded-scope approval.
- `record-only` means no current action.

Owner assignment does not change finding classification, P0/P1/P2 priority, review verdict, or authority. It cannot send `SCOPE_CHANGE_REQUIRED` or `NON_BLOCKING_NOTE` into the repair loop. Continue to fix only `BLOCKING_IN_SCOPE` findings.

## Converge and Stop

Fix only `BLOCKING_IN_SCOPE` findings, re-run affected validation, and have the same reviewer re-check the updated diff. A changed diff invalidates the prior approval. Non-blocking findings do not prevent `APPROVED`.

As long as a safe minimum in-scope fix remains and affected validation can run, apply that fix, rerun only the affected validation, and return the changed diff to the same reviewer. Do not use cycle count, elapsed time, file count, or finding count as a stop condition. Continue until the reviewer returns `APPROVED` or current evidence establishes a real blocker.

Stop automatic repair only for a concrete condition: resolution requires a scope choice, user authority, or additional permission; there is no safe in-scope fix; another attempt cannot produce new effective implementation or validation evidence; or a necessary environment, tool, reviewer, review input, or verdict is unavailable or unreliable. Report the condition and existing evidence instead of retrying unchanged work. User direction may resolve a scope choice or authorize a changed scope, but it cannot replace missing correctness or review evidence. Do not add a second reviewer merely to seek a favorable verdict.

Apply the main entry's low-probability rule to review findings: probability alone cannot create design, implementation, or test expansion or a blocking finding. Require both current evidence and a concrete high-risk consequence, then take only the risk-matched minimum measure.

Once approved, stop reviewing. Do not add another reviewer, seek consensus, or repeat the same review without a new diff or new material evidence. Independent review must not expand the approved scope or validation boundary.

Do not self-approve or fabricate review evidence. If required review remains unavailable, inconclusive, or unapproved after safe in-scope fixes, the task is blocked.
