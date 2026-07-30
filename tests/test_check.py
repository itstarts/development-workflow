from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "scripts" / "check.py"


class CheckScriptTests(unittest.TestCase):
    def test_single_skill_gate_passes(self) -> None:
        result = subprocess.run(
            [sys.executable, "-B", str(CHECK), "--skill", "developing-software"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("checks passed", result.stdout)

    def test_unknown_skill_is_rejected(self) -> None:
        result = subprocess.run(
            [sys.executable, "-B", str(CHECK), "--skill", "legacy-workflow"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertNotEqual(0, result.returncode)
        self.assertIn("only developing-software is published", result.stderr)


if __name__ == "__main__":
    unittest.main()
