# Current-Skill RED: formal artifact activation

Before the production description changed, the focused contract command was:

```text
.venv/bin/python skills/creating-development-specs-and-plans/tests/test_skill_contract.py CreatingSpecsAndPlansContractTests.test_trigger_description_scopes_formal_repository_artifacts CreatingSpecsAndPlansContractTests.test_trigger_description_excludes_non_artifact_discussion -v
```

The run executed two tests and produced thirteen failing subtests. The prior frontmatter described use only after users already had approved product requirements. It did not state that a formal repository spec/plan deliverable should select the Skill so the Skill can validate missing approval evidence and fail closed, and it did not state the reliable-handoff or ordinary-discussion boundaries.

This is direct metadata-contract RED for case 02. It does not claim that a natural runtime false positive was reproduced. A separate natural run of the prior v0.1.8 description also excluded case 18, so the negative boundary is treated as contract hardening.
