---
name: developing-software
description: Use when the user asks Codex to implement, change, refactor, or fix software and wants one flow from an explicit requirement and design through implementation, validation, and independent review without mandatory PRD, spec, plan, or handoff artifacts.
---

# Developing Software

## Goal

Move a software request to a verified, independently reviewed result in one proportional flow. Follow higher-priority user and repository rules. Do not recreate a document pipeline or ask the user to approve facts that are already explicit.

## Workflow

### 1. Establish the Requirement

Inspect the applicable rules, current code, configuration, tests, documentation, `git status`, and relevant diff. In the conversation, state a compact task brief:

- goal and observable result;
- scope and non-goals;
- acceptance criteria;
- constraints and material unknowns.

Resolve ambiguity from repository evidence first. Ask only when the answer can change business semantics, a public contract, data, permission, security, money, migration, an irreversible result, or sufficient validation. A request to implement, change, refactor, or fix is implementation authorization for its stated scope; approval of one scope does not authorize expansion or external operations.

### 2. Classify Small or Large

Use this classification for a newly presented standalone request to decide whether it needs formal requirements/design documents. Treat it as small only when all of these are true:

- it has one independently acceptable user result;
- scope, non-goals, business rules, and completion criteria are clear;
- the change is local and reversible, with no architecture, shared-component, or public-contract change;
- it does not touch data models, migrations, permissions, security, money, irreversible operations, concurrency, transactions, consistency, or external production state;
- it can finish in the current task with conclusive focused validation.

Cross-file or full-stack work is not automatically large. If any condition above is false, if the request contains multiple independently acceptable results, or if it needs cross-session phases or key decomposition decisions, classify it as large. Perform bounded read-only discovery before asking when evidence can resolve the classification.

### 3. Provide the Design

Before production writes, provide a concise design covering affected modules and boundaries, important data flow or contracts, key tradeoffs, risks, 3–7 implementation steps, and validation.

For a small request, keep the requirement and design in the conversation and continue directly.

For a large request, follow the project document convention or load [requirements template](assets/requirements-template.md) and [design template](assets/design-template.md). Create one requirements document and one overall design document. Review them together as one package under [review contract](references/review-contract.md), repair them to `APPROVED`, then obtain the user's confirmation of the current package and proposed child-request split.

Implement a large request only through confirmed bounded child requests. A child inherits the approved parent package and is not reclassified as a standalone request. At the start of each child, reread the parent documents and state the current slice in the conversation. Do not create another requirements/design pair. A child may implement data, permission, migration, concurrency, or another high-risk boundary explicitly covered by the parent design; keep the applicable high-risk validation and specialist final review, but do not repeat the parent document review. If implementation evidence changes parent scope, acceptance, architecture, contracts, or key decomposition, update only affected content, re-review the package with the same reviewer, and ask the user to reconfirm the changed business scope or key choice.

Create `progress.md` only when cross-session state cannot be recovered from the parent documents, Git diff, and validation evidence.

### 4. Implement the Smallest Sufficient Change

Preserve user changes and existing contracts. Reproduce bugs before fixing them. Prefer focused behavior tests for observable changes; do not manufacture tests for documentation or deterministic mechanical edits.

The Main Agent owns requirements, design, shared decisions, integration, validation, and completion. It may delegate bounded read-only discovery to `explorer` or independent file slices to `worker`. Give each delegate only the required context, allowed scope, non-goals, and expected evidence. Do not delegate the whole task or add specialized worker roles.

Stop before writing a real expansion to behavior, contracts, dependencies, data, permissions, security, money, migration, concurrency, transactions, consistency, validation boundaries, or external-state authority.

### 5. Validate

Run the smallest sufficient checks for the affected behavior and files. Expand only when shared or high-risk behavior, repository rules, an inconclusive focused check, or unexpected impact requires it.

Treat timeout, cancellation, missing exit status, truncated output, and environment failure as inconclusive. Attribute unrelated pre-existing failures without fixing them outside scope. After a relevant repair, rerun only invalidated checks plus any required parent gate.

### 6. Review and Converge

After validation, apply [review contract](references/review-contract.md). Production-code changes normally require one independent final review. Pure documentation, formatting, comments, or deterministic mechanical changes may be exempt when narrow checks are conclusive.

Before writing a repair, independently verify and classify each finding against the approved requirement, repository evidence, and current scope. Fix only confirmed `BLOCKING_IN_SCOPE` findings with the smallest repair; return `SCOPE_CHANGE_REQUIRED` to the user and record `NON_BLOCKING_NOTE` without changing code for it. The reviewer's proposed implementation is non-binding: the Main Agent owns the repair design and gives a worker only the accepted problem, allowed scope, non-goals, required outcome, and validation. Revalidate affected behavior and ask the same reviewer to inspect only the original blockers, repair delta, and possible regressions from that delta. `APPROVED` ends the loop. Expansion, missing authority, unavailable evidence, or no safe in-scope fix is a real block.

### 7. Complete Truthfully

Inspect the final diff and working tree. Report changed behavior and files, validation commands and results, the actual reviewer and verdict or concrete exemption reason, unrelated failures, and remaining limitations.

Do not commit, push, merge, release, deploy, install, or change external state unless the user explicitly authorized that operation.

## Boundaries

- Requirement and design are mandatory; standalone artifacts are not.
- Small standalone requests use conversation state; large requests use one reviewed requirements + design package and confirmed bounded child slices.
- One final review is enough unless a distinct data or visual risk needs a specialist.
- Review never replaces validation or user authorization.
- Ordinary explorer/worker results are not review verdicts.
- Missing evidence remains missing.
