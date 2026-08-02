from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class RepositoryContractTests(unittest.TestCase):
    def test_repository_validator_passes(self) -> None:
        result = subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts" / "validate_repo.py")],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("repository validated", result.stdout)

    def test_plugin_exposes_one_skill_and_no_hook(self) -> None:
        manifest = json.loads(
            (ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        self.assertEqual("development-workflow", manifest["name"])
        self.assertEqual("0.2.0", manifest["version"])
        self.assertEqual("./skills/", manifest["skills"])
        self.assertFalse((ROOT / "hooks").exists())
        self.assertFalse((ROOT / ".codex" / "agents").exists())
        self.assertEqual(
            ["developing-software"],
            sorted(path.name for path in (ROOT / "skills").iterdir() if path.is_dir()),
        )

    def test_project_rules_require_evidence_before_reporting_version_mismatch(self) -> None:
        text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        for marker in (
            "源码仓库与正式安装副本、插件缓存位于不同路径是正常状态",
            "不得仅凭路径差异判断版本不一致",
            "manifest 版本",
            "固定 ref/tag",
            "文件内容比较",
        ):
            self.assertIn(marker, text)

    def test_public_workflow_keeps_quality_without_old_pipeline(self) -> None:
        texts = [
            (ROOT / "README.md").read_text(encoding="utf-8"),
            (ROOT / "docs" / "workflow.md").read_text(encoding="utf-8"),
            (ROOT / "skills" / "developing-software" / "SKILL.md").read_text(
                encoding="utf-8"
            ),
        ]
        joined = "\n".join(texts)
        for marker in (
            "需求",
            "设计",
            "验证",
            "独立复审",
            "explorer",
            "worker",
        ):
            self.assertIn(marker, joined)
        for retired in (
            "routing-development-workflows",
            "creating-product-requirements",
            "creating-development-specs-and-plans",
            "generating-development-prompts",
            "implementing-bounded-changes",
            "managing-agents-rules",
            "collaboration_guard",
        ):
            self.assertNotIn(retired, joined)

    def test_security_policy_matches_current_release(self) -> None:
        manifest = json.loads(
            (ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        text = (ROOT / "SECURITY.md").read_text(encoding="utf-8")
        self.assertIn(f'`v{manifest["version"]}`', text)
        self.assertIn("单一 `developing-software` skill", text)
        self.assertIn("仓库不发布 Hook 或项目专属 reviewer", text)
        for stale in ("`v0.1.11`", "六个 skill", "项目级 reviewer"):
            self.assertNotIn(stale, text)

    def test_evaluation_matrix_covers_eight_decision_boundaries(self) -> None:
        rubric = json.loads(
            (
                ROOT
                / "evaluations"
                / "developing-software"
                / "rubric.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual("developing-software", rubric["skill"])
        self.assertEqual(8, len(rubric["cases"]))
        for case in rubric["cases"]:
            with self.subTest(case=case["id"]):
                self.assertTrue(case["expected"])
                self.assertTrue(
                    (
                        ROOT
                        / "evaluations"
                        / "developing-software"
                        / "cases"
                        / f'{case["id"]}.md'
                    ).is_file()
                )


if __name__ == "__main__":
    unittest.main()
