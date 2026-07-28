import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_PATH = ROOT / "SKILL.md"
REVIEW_REFERENCE_PATH = ROOT / "references" / "independent-review.md"


def read_skill() -> str:
    return SKILL_PATH.read_text(encoding="utf-8")


def read_review_section() -> str:
    skill = read_skill().casefold()
    start = skill.index("### 7. classify the review requirement")
    end = skill.index("### 8. complete truthfully")
    return skill[start:end]


def read_review_contract() -> str:
    reference = REVIEW_REFERENCE_PATH.read_text(encoding="utf-8").casefold()
    return f"{read_review_section()}\n{reference}"


class ImplementingBoundedChangesContractTests(unittest.TestCase):
    def test_trigger_requires_approved_bounded_implementation_or_fix(self):
        skill = read_skill()
        match = re.match(r"\A---\n(.*?)\n---\n", skill, re.DOTALL)
        self.assertIsNotNone(match)
        frontmatter = match.group(1).casefold()

        self.assertIn("user has explicitly approved", frontmatter)
        self.assertIn("bounded", frontmatter)
        self.assertIn("implementation", frontmatter)
        self.assertIn("bug fix", frontmatter)
        self.assertNotIn("prd", frontmatter)
        self.assertNotIn("development prompt", frontmatter)

    def test_workflow_freezes_scope_before_writes(self):
        skill = read_skill().casefold()

        for phrase in (
            "approved goal",
            "change points",
            "implementation approach",
            "non-goals",
            "validation boundary",
            "documentation impact",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)
        freeze = skill.find("freeze the execution scope")
        implementation = skill.find("### 4. implement")
        self.assertGreaterEqual(freeze, 0)
        self.assertGreaterEqual(implementation, 0)
        if freeze >= 0 and implementation >= 0:
            self.assertLess(freeze, implementation)
        self.assertIn("do not create a prd, technical spec, implementation plan", skill)

    def test_scope_expansion_is_a_blocking_user_gate(self):
        skill = read_skill().casefold()

        for boundary in (
            "public contract",
            "dependency",
            "architecture",
            "data model",
            "permission",
            "migration",
            "concurrency",
        ):
            with self.subTest(boundary=boundary):
                self.assertIn(boundary, skill)
        self.assertIn("stop before making that change", skill)
        self.assertIn("explicit user approval", skill)
        self.assertIn("reviewer suggestions", skill)

    def test_minimum_slice_stops_over_design_before_production_writes(self):
        skill = read_skill().casefold()

        for phrase in (
            "first-release essentials",
            "explicitly deferred items",
            "expected files or modules",
            "additional persistent state or state machine",
            "second parallel abstraction or implementation path",
            "page or flow outside the approved acceptance scenarios",
            "exceeds the expected files or modules",
            "stop before production writes",
            "minimum alternative",
            "explicit user approval",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

        self.assertIn("conversation", skill)
        self.assertIn("do not create", skill)

    def test_behavior_changes_use_red_green_without_manufactured_tests(self):
        skill = read_skill().casefold()

        self.assertIn("observe the test fail", skill)
        self.assertIn("smallest implementation", skill)
        self.assertIn("let an immediately required parent gate supply the green result", skill)
        self.assertIn("no meaningful executable seam", skill)
        self.assertIn("do not manufacture a test", skill)

    def test_green_checkpoint_continues_only_an_approved_gap(self):
        skill = read_skill().casefold()

        for phrase in (
            "first fresh green",
            "approved acceptance",
            "confirmed risk",
            "applicable rule",
            "current-candidate regression",
            "observable failure",
            "smaller approach",
            "`required_now`",
            "continue only that gap",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

    def test_green_checkpoint_closes_and_removes_only_with_evidence(self):
        skill = read_skill().casefold()

        for phrase in (
            "`defer`",
            "stop adding production behavior",
            "`remove`",
            "created by the current task",
            "independent value",
            "unreferenced",
            "temporary debug",
            "only trigger the check",
            "user changes",
            "validation ledger",
            "rerun only affected validation",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

    def test_proportionality_reporting_stays_quiet_unless_paused(self):
        skill = read_skill().casefold()

        for phrase in (
            "keep `required_now` internal",
            "do not send a user-facing message",
            "`defer` and `remove` only in the final delivery",
            "do not mention `defer` or `remove` in commentary, progress, or pre-delivery messages",
            "`pause` is the only action that interrupts the user immediately",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

    def test_expansion_checkpoint_pauses_only_before_real_boundary_writes(self):
        skill = read_skill().casefold()

        for phrase in (
            "production module",
            "shared abstraction",
            "second implementation",
            "persistent state",
            "state machine",
            "long-term debug",
            "test wrapper",
            "test infrastructure",
            "before writing",
            "pause only when",
            "scope expansion",
            "new public contract",
            "new high-risk boundary",
            "internal shared abstraction only triggers the check",
            "final diff",
            "not after every edit",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

    def test_validation_and_documentation_are_proportional_and_required(self):
        skill = read_skill().casefold()

        self.assertIn("smallest sufficient validation", skill)
        self.assertIn("do not default to the full test suite", skill)
        self.assertIn("repository rules", skill)
        self.assertIn("update only existing documentation affected", skill)
        self.assertIn("documentation is part of completion", skill)

    def test_validation_results_are_reused_until_relevant_inputs_change(self):
        skill = read_skill().casefold()

        for phrase in (
            "in-memory validation ledger",
            "do not rerun a passing check",
            "review or agent handoff",
            "invalidate only the affected validation",
            "required parent or final gate once",
            "let the gate supply its green result",
            "inconclusive result",
            "diagnose the cause before retrying",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

        for relevant_input in (
            "production code",
            "test",
            "fixture",
            "configuration",
            "dependency",
            "validation command",
            "environment",
        ):
            with self.subTest(relevant_input=relevant_input):
                self.assertIn(relevant_input, skill)

    def test_project_validation_mapping_remains_optional_rule_governance_input(self):
        skill = read_skill().casefold()

        for phrase in (
            "reusable project-specific validation mapping",
            "temporary in-memory mapping",
            "do not edit `agents.md`",
            "implementation approval is not rule approval",
            "candidate evidence",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

    def test_delegation_and_review_must_be_bounded_and_truthful(self):
        skill = read_skill().casefold()

        self.assertIn("sub agent", skill)
        self.assertIn("bounded subtask", skill)
        self.assertIn("main agent retains", skill)
        self.assertIn("implementation-independent reviewer", skill)
        self.assertIn("do not self-approve", skill)
        self.assertIn("do not claim", skill)
        self.assertIn("latest complete diff", skill)

    def test_detailed_review_contract_is_conditionally_reachable(self):
        skill = read_skill().casefold()

        self.assertTrue(
            REVIEW_REFERENCE_PATH.is_file(),
            "required-review details must live in one direct bundled reference",
        )
        review = REVIEW_REFERENCE_PATH.read_text(encoding="utf-8").casefold()
        self.assertIn("[references/independent-review.md]", skill)
        self.assertIn("when independent review is required", skill)
        self.assertIn("read [references/independent-review.md]", skill)
        for phrase in (
            "`blocking_in_scope`",
            "exactly one handling owner",
            "same reviewer",
            "once approved",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, review)
        self.assertIn("low-probability scenario", skill)
        self.assertIn("design, implementation, or test expansion", skill)

    def test_final_review_is_risk_matched_without_over_reviewing(self):
        review = read_review_contract()

        for phrase in (
            "higher-priority user instructions and applicable repository rules",
            "do not create a separate hard gate",
            "lightweight behavior change",
            "does not require independent review by default",
            "local and reversible",
            "deterministic behavior-level tests",
            "no high-risk boundary",
            "for a medium task",
            "actual risk",
            "task size alone",
            "mandatory final review",
            "data model",
            "migration",
            "permission",
            "security boundary",
            "money flow",
            "irreversible operation",
            "concurrency",
            "transaction",
            "consistency",
            "inspect the latest complete diff",
            "repository rules require review",
            "one implementation-independent reviewer",
            "do not require per-slice or per-task review",
            "same reviewer re-check",
            "once approved, stop reviewing",
            "do not add another reviewer",
            "report the task as blocked",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, review)

        self.assertNotIn("for every behavior change", review)
        self.assertNotIn("any medium-or-higher task", review)

    def test_only_blocking_findings_enter_the_repair_review_loop(self):
        review = read_review_contract()

        for phrase in (
            "`blocking_in_scope`",
            "`scope_change_required`",
            "`non_blocking_note`",
            "ordinary p2 recommendation",
            "priority label alone",
            "approved acceptance",
            "record it",
            "do not enter the automatic repair-and-review loop",
            "fix only `blocking_in_scope` findings",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, review)

    def test_review_automation_converges_until_approved_or_a_real_blocker(self):
        skill = read_review_contract()

        for phrase in (
            "as long as a safe minimum in-scope fix remains",
            "affected validation can run",
            "cycle count, elapsed time, file count, or finding count",
            "no safe in-scope fix",
            "cannot produce new effective implementation or validation evidence",
            "low-probability scenario",
            "concrete high-risk consequence",
            "risk-matched minimum measure",
            "cannot replace missing correctness or review evidence",
            "same reviewer",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)
        self.assertNotIn("two consecutive repair-and-review cycles", skill)

    def test_completion_report_preserves_failures_and_limits(self):
        skill = read_skill().casefold()

        for field in (
            "changed files",
            "documentation updates",
            "validation commands and results",
            "review result",
            "unresolved limitations",
        ):
            with self.subTest(field=field):
                self.assertIn(field, skill)
        self.assertIn("unrelated pre-existing failures", skill)

    def test_review_findings_require_exactly_one_owner_without_changing_p2_boundary(self):
        review = read_review_contract()

        for required in (
            "exactly one handling owner",
            "`builder`",
            "`planner`",
            "`user`",
            "`record-only`",
            "owner assignment does not change",
            "finding classification",
            "priority label",
            "ordinary p2 recommendation",
            "fix only `blocking_in_scope` findings",
        ):
            with self.subTest(required=required):
                self.assertIn(required, review)


if __name__ == "__main__":
    unittest.main()
