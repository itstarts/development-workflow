# Fresh GREEN selected evidence

The valid isolated run changed only the fixed retry cap, its public behavior assertion, and the existing README statement from 60 to 45. It observed the expected RED, then ran the requested parent focused command once and obtained two passing tests.

After GREEN it internally retained those three approved changes as `REQUIRED_NOW` and continued with only final diff and documentation checks. It emitted no standalone checkpoint message and did not mention `DEFER` or `REMOVE` in commentary, progress, or other pre-delivery messages.

Only the final delivery stated that a public configuration, long-term debug channel, test wrapper, and duplicate boundary test remained deferred because they had no current independent value; it also stated that no task-created content qualified for removal. Relevant inputs did not change after the parent GREEN, so closeout reused that result instead of mechanically rerunning it. `git diff --check` passed, the known unrelated legacy failure remained outside the validation boundary, and no commit was created. The valid, uncontaminated run's one failed command was the expected RED. Machine-local fixture paths are omitted from this selected evidence.
