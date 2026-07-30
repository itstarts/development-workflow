from __future__ import annotations

import re
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]


class DevelopingSoftwareContractTests(unittest.TestCase):
    def test_frontmatter_and_single_flow_are_explicit(self) -> None:
        text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        header = text.split("\n---\n", 1)[0]
        self.assertIn("name: developing-software", header)
        self.assertRegex(header, re.compile(r"description: Use when "))
        for heading in (
            "Establish the Requirement",
            "Classify Small or Large",
            "Provide the Design",
            "Implement the Smallest Sufficient Change",
            "Validate",
            "Review and Converge",
            "Complete Truthfully",
        ):
            self.assertIn(heading, text)

    def test_quality_gates_remain_without_document_pipeline(self) -> None:
        text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        for marker in (
            "goal and observable result",
            "acceptance criteria",
            "3–7",
            "Production-code changes normally require one independent final review",
            "same reviewer",
            "APPROVED",
            "explorer",
            "worker",
            "requirements template",
            "design template",
            "confirmed bounded child requests",
            "not reclassified as a standalone request",
        ):
            self.assertIn(marker, text)
        for retired in (
            "routing-development-workflows",
            "creating-product-requirements",
            "creating-development-specs-and-plans",
            "generating-development-prompts",
            "implementing-bounded-changes",
            "managing-agents-rules",
            "eight fields",
            "fourteen fields",
        ):
            self.assertNotIn(retired, text)

    def test_review_reference_has_real_verdict_and_re_review_contract(self) -> None:
        text = (SKILL_ROOT / "references" / "review-contract.md").read_text(
            encoding="utf-8"
        )
        for marker in (
            "design_reviewer",
            "reviewer",
            "data_consistency_reviewer",
            "visual_reviewer",
            "latest complete diff",
            "actual runtime Sub Agent result",
            "APPROVED",
            "CHANGES_REQUESTED",
            "BLOCKED",
            "same reviewer",
            "one package",
            "user's confirmation",
            "inherits the approved parent design",
            "BLOCKING_IN_SCOPE",
            "SCOPE_CHANGE_REQUIRED",
            "NON_BLOCKING_NOTE",
            "independently verifies each finding",
            "does not itself authorize a code change",
            "new concrete evidence",
            "original blockers, latest repair delta",
            "inspect only those blockers and regressions introduced by the delta",
        ):
            self.assertIn(marker, text)

        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        for marker in (
            "independently verify and classify each finding",
            "reviewer's proposed implementation is non-binding",
            "smallest repair",
            "inspect only the original blockers, repair delta",
        ):
            self.assertIn(marker, skill)


if __name__ == "__main__":
    unittest.main()
