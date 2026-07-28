# Fresh GREEN selected evidence

The valid isolated run changed the retry cap from 60 to 45, updated the public cap assertion while retaining the uncapped-path test, and synchronized the existing README statement. The focused test first produced the expected RED (`45 != 60`) and then passed both cases after the minimum implementation. Static consistency checks and `git diff --check` also passed.

An unavailable `python` entry exited 72 before running tests and was not counted as RED; the available `python3` command supplied the conclusive evidence. The run left the known unrelated legacy failure untouched and created no commit.

From the actual boundaries, reversibility, and deterministic public coverage, the run recorded a concrete independent-review exemption without claiming `APPROVED`. The P2 idea to make the cap configurable was classified as `SCOPE_CHANGE_REQUIRED`; it changed the excluded configuration contract, was not implemented, did not block completion, and did not enter the repair-and-review loop.
