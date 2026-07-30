from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VERIFY = ROOT / "scripts" / "verify_install.py"
SKILL = ROOT / "skills" / "developing-software"


def stage(destination: Path) -> Path:
    installed = destination / "skills" / "developing-software"
    installed.parent.mkdir(parents=True)
    shutil.copytree(SKILL, installed)
    return installed


class VerifyInstallTests(unittest.TestCase):
    def run_verify(self, codex_home: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [
                sys.executable,
                "-B",
                str(VERIFY),
                "--codex-home",
                str(codex_home),
                "--skill",
                "developing-software",
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_matching_payload_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            codex_home = Path(tmp)
            stage(codex_home)
            result = self.run_verify(codex_home)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("matches source", result.stdout)

    def test_different_and_extra_files_are_reported(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            codex_home = Path(tmp)
            installed = stage(codex_home)
            (installed / "SKILL.md").write_text("changed\n", encoding="utf-8")
            (installed / "extra.txt").write_text("extra\n", encoding="utf-8")
            result = self.run_verify(codex_home)
        self.assertEqual(1, result.returncode)
        self.assertIn("different: SKILL.md", result.stdout)
        self.assertIn("extra: extra.txt", result.stdout)

    def test_symlink_is_rejected_as_non_regular(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            codex_home = Path(tmp)
            installed = stage(codex_home)
            target = installed / "references" / "review-contract.md"
            target.unlink()
            target.symlink_to(SKILL / "references" / "review-contract.md")
            result = self.run_verify(codex_home)
        self.assertEqual(2, result.returncode)
        self.assertIn("non-regular", result.stderr)


if __name__ == "__main__":
    unittest.main()
