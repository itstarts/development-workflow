#!/usr/bin/env python3
"""Compare an installed skill payload with the repository source."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME = "developing-software"
PUBLISHABLE_DIRS = ("agents", "assets", "references", "scripts", "tests")


def source_files(skill_root: Path) -> dict[Path, Path]:
    files = {Path("SKILL.md"): skill_root / "SKILL.md"}
    for directory in PUBLISHABLE_DIRS:
        root = skill_root / directory
        if root.is_dir():
            for path in root.rglob("*"):
                if path.is_file():
                    files[path.relative_to(skill_root)] = path
    return files


def installed_files(skill_root: Path) -> tuple[dict[Path, Path], list[str]]:
    files: dict[Path, Path] = {}
    errors: list[str] = []
    for path in skill_root.rglob("*"):
        relative = path.relative_to(skill_root)
        if path.is_symlink():
            errors.append(f"non-regular: {relative}")
        elif path.is_file():
            files[relative] = path
        elif not path.is_dir():
            errors.append(f"non-regular: {relative}")
    return files, errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--codex-home", required=True, type=Path)
    parser.add_argument("--skill", action="append")
    args = parser.parse_args()

    skills = args.skill or [SKILL_NAME]
    if skills != [SKILL_NAME]:
        parser.error(f"only {SKILL_NAME} is published")
    if not args.codex_home.is_dir() or args.codex_home.is_symlink():
        print("invalid CODEX_HOME", file=sys.stderr)
        return 2

    source_root = ROOT / "skills" / SKILL_NAME
    installed_root = args.codex_home / "skills" / SKILL_NAME
    if not installed_root.is_dir() or installed_root.is_symlink():
        print(f"missing or invalid installed skill: {SKILL_NAME}", file=sys.stderr)
        return 2

    expected = source_files(source_root)
    actual, type_errors = installed_files(installed_root)
    if type_errors:
        for error in type_errors:
            print(error, file=sys.stderr)
        return 2

    problems: list[str] = []
    for relative in sorted(set(expected) - set(actual)):
        problems.append(f"missing: {relative}")
    for relative in sorted(set(actual) - set(expected)):
        problems.append(f"extra: {relative}")
    for relative in sorted(set(expected) & set(actual)):
        try:
            different = expected[relative].read_bytes() != actual[relative].read_bytes()
        except OSError as exc:
            print(f"read error: {relative}: {exc}", file=sys.stderr)
            return 2
        if different:
            problems.append(f"different: {relative}")

    if problems:
        for problem in problems:
            print(problem)
        return 1
    print(f"{SKILL_NAME}: installed payload matches source")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
