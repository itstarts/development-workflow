#!/usr/bin/env python3
"""Validate the compact development-workflow repository offline."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME = "developing-software"
SKILL_ROOT = ROOT / "skills" / SKILL_NAME
EXPECTED_CASES = {
    "01-ordinary-feature",
    "02-bug-fix",
    "03-high-risk-migration",
    "04-doc-only",
    "05-material-scope-change",
    "06-review-repair",
    "07-large-decomposition",
    "08-cross-file-small",
}
REQUIRED_FILES = (
    "AGENTS.md",
    "README.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "CHANGELOG.md",
    ".codex-plugin/plugin.json",
    ".agents/plugins/marketplace.json",
    "docs/install.md",
    "docs/workflow.md",
    "skills/developing-software/SKILL.md",
    "skills/developing-software/agents/openai.yaml",
    "skills/developing-software/assets/requirements-template.md",
    "skills/developing-software/assets/design-template.md",
    "skills/developing-software/references/review-contract.md",
    "evaluations/developing-software/rubric.json",
)
RETIRED_RUNTIME_NAMES = (
    "routing-development-workflows",
    "creating-product-requirements",
    "creating-development-specs-and-plans",
    "generating-development-prompts",
    "implementing-bounded-changes",
    "managing-agents-rules",
    "collaboration_guard",
)


def load_frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise ValueError("missing or invalid frontmatter")
    raw = text[4 : text.index("\n---\n", 4)]
    fields: dict[str, str] = {}
    for line in raw.splitlines():
        if ":" not in line:
            raise ValueError("invalid frontmatter line")
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    return fields


def validate() -> list[str]:
    errors: list[str] = []
    for relative in REQUIRED_FILES:
        if not (ROOT / relative).is_file():
            errors.append(f"missing required file: {relative}")

    skill_dirs = sorted(
        path.name
        for path in (ROOT / "skills").iterdir()
        if path.is_dir()
    )
    if skill_dirs != [SKILL_NAME]:
        errors.append(f"skills must contain only {SKILL_NAME}")
    if (ROOT / "hooks").exists():
        errors.append("hooks directory must not exist")
    if (ROOT / ".codex" / "agents").exists():
        errors.append("repository-specific agents must not exist")

    try:
        frontmatter = load_frontmatter(SKILL_ROOT / "SKILL.md")
    except (OSError, UnicodeError, ValueError) as exc:
        errors.append(f"invalid skill frontmatter: {exc}")
    else:
        if set(frontmatter) != {"name", "description"}:
            errors.append("skill frontmatter must contain only name and description")
        if frontmatter.get("name") != SKILL_NAME:
            errors.append("skill name mismatch")
        if not frontmatter.get("description", "").startswith("Use when "):
            errors.append("skill description must start with Use when")

    try:
        metadata = yaml.safe_load(
            (SKILL_ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
        )
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        errors.append(f"invalid openai.yaml: {exc}")
    else:
        interface = metadata.get("interface") if isinstance(metadata, dict) else None
        if not isinstance(interface, dict) or set(interface) != {
            "display_name",
            "short_description",
            "default_prompt",
        }:
            errors.append("openai.yaml interface contract mismatch")
        elif "$developing-software" not in str(interface.get("default_prompt")):
            errors.append("openai.yaml default prompt must reference the skill")

    manifest = None
    try:
        manifest = json.loads(
            (ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        errors.append(f"invalid plugin manifest: {exc}")
    if isinstance(manifest, dict):
        if manifest.get("name") != "development-workflow":
            errors.append("plugin name mismatch")
        if manifest.get("version") != "0.2.0":
            errors.append("plugin version mismatch")
        if manifest.get("skills") != "./skills/":
            errors.append("plugin skills path mismatch")
        if "hooks" in manifest:
            errors.append("plugin manifest must not expose hooks")

    try:
        marketplace = json.loads(
            (ROOT / ".agents" / "plugins" / "marketplace.json").read_text(
                encoding="utf-8"
            )
        )
        entry = marketplace["plugins"][0]
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, IndexError, TypeError) as exc:
        errors.append(f"invalid marketplace: {exc}")
    else:
        expected_ref = f'v{manifest.get("version")}' if isinstance(manifest, dict) else None
        if entry.get("name") != "development-workflow":
            errors.append("marketplace plugin name mismatch")
        source = entry.get("source")
        if not isinstance(source, dict) or source.get("ref") != expected_ref:
            errors.append("marketplace ref must match plugin version")

    case_dir = ROOT / "evaluations" / SKILL_NAME / "cases"
    case_names = (
        {path.stem for path in case_dir.glob("*.md")} if case_dir.is_dir() else set()
    )
    if case_names != EXPECTED_CASES:
        errors.append("evaluation cases mismatch")
    try:
        rubric = json.loads(
            (ROOT / "evaluations" / SKILL_NAME / "rubric.json").read_text(
                encoding="utf-8"
            )
        )
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        errors.append(f"invalid evaluation rubric: {exc}")
    else:
        rubric_ids = {
            case.get("id")
            for case in rubric.get("cases", [])
            if isinstance(case, dict)
        }
        if rubric.get("skill") != SKILL_NAME or rubric_ids != EXPECTED_CASES:
            errors.append("evaluation rubric case mismatch")

    current_contract_paths = (
        ROOT / "README.md",
        ROOT / "SECURITY.md",
        ROOT / "docs" / "workflow.md",
        SKILL_ROOT / "SKILL.md",
        SKILL_ROOT / "references" / "review-contract.md",
    )
    for path in current_contract_paths:
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"cannot read {path.relative_to(ROOT)}: {exc}")
            continue
        if re.search(r"/Users/[^/\s]+/", text):
            errors.append(f"machine-local path in {path.relative_to(ROOT)}")
        for retired in RETIRED_RUNTIME_NAMES:
            if retired in text:
                errors.append(f"retired runtime name in {path.relative_to(ROOT)}: {retired}")

    return errors


def main() -> int:
    errors = validate()
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print("development-workflow repository validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
