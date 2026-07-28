# Current-Skill RED: formal spec entry before PRD approval

Before the router applicability contract changed, the focused contract command was:

```text
.venv/bin/python skills/routing-development-workflows/tests/test_skill_contract.py RoutingDevelopmentWorkflowsContractTests.test_formal_spec_or_plan_entry_bypasses_router_before_prd_approval -v
```

The run failed six assertions. The prior router text treated only an approved PRD's specification or plan as a direct entry. It did not preserve a formal repository spec/plan request before PRD approval was validated, and it did not distinguish that deliverable from ordinary technical discussion or a path mention.

This is direct contract RED for case 07. It records the cross-Skill routing mismatch found by the release final reviewer and does not claim a reproduced runtime routing failure.
