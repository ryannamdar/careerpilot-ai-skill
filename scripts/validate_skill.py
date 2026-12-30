#!/usr/bin/env python3
"""Validate the CareerPilot AI skill's required files and local README links."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_NAME = "careerpilot-ai-skill"
REQUIRED = [
    "SKILL.md",
    "README.md",
    "references/resume-and-ats-playbook.md",
    "references/job-search-and-career-planning.md",
    "references/interviews-and-negotiation.md",
    "LICENSE",
]


def fail(message: str) -> None:
    print(f"ERROR: {message}")
    sys.exit(1)


for relative in REQUIRED:
    path = ROOT / relative
    if not path.is_file() or path.stat().st_size == 0:
        fail(f"Missing or empty required file: {relative}")

skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
if not skill.startswith("---\n"):
    fail("SKILL.md must start with YAML frontmatter.")
parts = skill.split("---", 2)
if len(parts) < 3:
    fail("SKILL.md frontmatter is not closed.")
frontmatter = parts[1]
name_match = re.search(r"(?m)^name:\s*([^\s#]+)\s*$", frontmatter)
description_match = re.search(r"(?m)^description:\s*(.*?)\s*$", frontmatter)
if not name_match or name_match.group(1) != EXPECTED_NAME:
    fail(f"Frontmatter name must be {EXPECTED_NAME}.")
if not description_match or not description_match.group(1).strip():
    fail("Frontmatter description must be non-empty.")
if len(description_match.group(1).strip()) > 1024:
    fail("Frontmatter description must be 1024 characters or fewer.")

readme = (ROOT / "README.md").read_text(encoding="utf-8")
if not re.search(r"(?m)^#\s+\S", readme):
    fail("README.md must contain a top-level heading.")

links = re.findall(r"\[[^\]]*\]\(([^)]+)\)", readme)
for target in links:
    target = target.strip().split("#", 1)[0]
    if not target or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith(("#", "/", "mailto:")):
        continue
    local_path = (ROOT / target).resolve()
    if not local_path.is_relative_to(ROOT.resolve()):
        fail(f"README link escapes repository: {target}")
    if not local_path.exists():
        fail(f"Broken README link: {target}")

print("CareerPilot AI validation passed.")
