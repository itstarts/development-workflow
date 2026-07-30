#!/usr/bin/env python3
"""Run the compact development-workflow validation gates."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME = "developing-software"


def run(command: list[str]) -> int:
    completed = subprocess.run(command, cwd=ROOT, check=False)
    return completed.returncode


def main() -> int:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--skill", action="append")
    group.add_argument("--full", action="store_true")
    args = parser.parse_args()

    selected = args.skill or []
    if selected and selected != [SKILL_NAME]:
        parser.error(f"only {SKILL_NAME} is published")

    commands: list[list[str]] = []
    if args.full:
        commands.append(
            [
                sys.executable,
                "-B",
                "-m",
                "unittest",
                "discover",
                "-s",
                "tests",
                "-p",
                "test_*.py",
            ]
        )
    commands.extend(
        [
            [
                sys.executable,
                "-B",
                "-m",
                "unittest",
                "discover",
                "-s",
                str(ROOT / "skills" / SKILL_NAME / "tests"),
                "-p",
                "test_*.py",
            ],
            [sys.executable, "-B", str(ROOT / "scripts" / "validate_repo.py")],
        ]
    )

    for command in commands:
        status = run(command)
        if status:
            return status
    print("development-workflow checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
