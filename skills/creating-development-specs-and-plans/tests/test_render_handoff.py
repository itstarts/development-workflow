import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "render_handoff.py"


def workflow_payload(view="full"):
    return {
        "schema_version": 1,
        "handoff_schema": "workflow",
        "view": view,
        "canonical": {
            "requirements_path": "/workspace/docs/requirements/order-approval.md",
            "requirements_topic": "order-approval",
            "requirements_scope": "feature",
            "requirements_understanding_confidence": 97,
            "requirements_understanding_confirmation": "approved",
            "requirements_user_approval": "approved",
            "requirements_independent_review": "approved",
            "specification_gate": "open",
            "spec_path": "/workspace/docs/specs/order-approval-design.md",
            "spec_user_approval": "approved",
            "spec_independent_review": "approved",
            "plan_path": "/workspace/docs/plans/order-approval.md",
            "plan_review_status": "approved",
            "implementation_gate": "open",
        },
        "stage": None,
        "next_step": None,
    }


def run_renderer(payload):
    stdin = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT)],
        input=stdin,
        capture_output=True,
        check=False,
    )


class RenderHandoffTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(SCRIPT.is_file(), "render_handoff.py is the missing target interface")

    def test_compact_view_supports_spec_and_plan_clarification(self):
        for stage in ("技术规格澄清", "实施计划澄清"):
            with self.subTest(stage=stage):
                payload = workflow_payload("compact")
                payload["stage"] = stage
                payload["next_step"] = "确认当前技术选择"

                result = run_renderer(payload)

                self.assertEqual(0, result.returncode, result.stderr.decode("utf-8"))
                self.assertEqual(
                    f"当前阶段：{stage}\n"
                    "主题：order-approval\n"
                    "下一步：确认当前技术选择\n".encode("utf-8"),
                    result.stdout,
                )
                self.assertEqual(b"", result.stderr)
                self.assertNotIn(b"\r", result.stdout)

    def test_full_workflow_view_preserves_fourteen_field_order(self):
        result = run_renderer(workflow_payload())

        self.assertEqual(0, result.returncode, result.stderr.decode("utf-8"))
        lines = result.stdout.decode("utf-8").splitlines()
        self.assertEqual(14, len(lines))
        self.assertEqual("需求文档：/workspace/docs/requirements/order-approval.md", lines[0])
        self.assertEqual("技术规格：/workspace/docs/specs/order-approval-design.md", lines[8])
        self.assertEqual("实施计划：/workspace/docs/plans/order-approval.md", lines[11])
        self.assertEqual("实施门禁：已开放", lines[-1])
        self.assertEqual(b"", result.stderr)
        self.assertNotIn(b"\r", result.stdout)

    def test_implementation_gate_conflict_fails_without_partial_stdout(self):
        payload = workflow_payload()
        payload["canonical"]["plan_review_status"] = "not-approved"

        result = run_renderer(payload)

        self.assertEqual(5, result.returncode)
        self.assertEqual(b"", result.stdout)
        self.assertEqual(
            {"code": "gate_conflict", "errors": ["/canonical/implementation_gate: conflict"]},
            json.loads(result.stderr.decode("utf-8")),
        )


if __name__ == "__main__":
    unittest.main()
