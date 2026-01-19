"""
Pytest configuration and shared fixtures for Claude Skills Factory tests.
"""

import os
import tempfile
import shutil
from pathlib import Path
from typing import Generator
import pytest


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for test files."""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path, ignore_errors=True)


@pytest.fixture
def sample_skill_yaml() -> str:
    """Return valid YAML frontmatter for a skill."""
    return """---
name: test-skill
description: A test skill for validating the skill creation framework.
---

# Test Skill

This is a test skill used in unit tests.
"""


@pytest.fixture
def invalid_skill_yaml_bad_name() -> str:
    """Return YAML frontmatter with invalid name (not kebab-case)."""
    return """---
name: Test Skill Name
description: A test skill with invalid naming.
---

# Test Skill
"""


@pytest.fixture
def invalid_skill_yaml_missing_description() -> str:
    """Return YAML frontmatter missing description."""
    return """---
name: test-skill
---

# Test Skill
"""


@pytest.fixture
def sample_skill_dir(temp_dir: Path, sample_skill_yaml: str) -> Path:
    """Create a complete sample skill directory structure."""
    skill_dir = temp_dir / "test-skill"
    skill_dir.mkdir()

    # Create SKILL.md
    (skill_dir / "SKILL.md").write_text(sample_skill_yaml)

    # Create optional directories
    (skill_dir / "scripts").mkdir()
    (skill_dir / "references").mkdir()
    (skill_dir / "assets").mkdir()

    # Create a sample script
    (skill_dir / "scripts" / "example.py").write_text("#!/usr/bin/env python3\nprint('Hello')\n")

    return skill_dir


@pytest.fixture
def sample_xml() -> str:
    """Return sample XML for testing utilities.py."""
    return """<?xml version="1.0" encoding="UTF-8"?>
<root>
  <item id="1">First item</item>
  <item id="2">Second item</item>
  <item id="3">Third item</item>
</root>
"""


@pytest.fixture
def repo_root() -> Path:
    """Return the repository root directory."""
    # Assumes tests are in /tests/ and repo root is parent
    return Path(__file__).parent.parent


@pytest.fixture
def claude_skills_examples_dir(repo_root: Path) -> Path:
    """Return the Claude Skills Examples directory."""
    return repo_root / "Claude Skills Examples"
