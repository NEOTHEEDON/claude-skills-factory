"""
Tests for init_skill.py script.
"""

import pytest
from pathlib import Path
import sys

# Add scripts directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from init_skill import slugify, init_skill, create_skill_template


def test_slugify_basic():
    """Test basic slugification."""
    assert slugify("My Test Skill") == "my-test-skill"
    assert slugify("Web Testing") == "web-testing"
    assert slugify("Simple") == "simple"


def test_slugify_with_numbers():
    """Test slugification with numbers."""
    assert slugify("Skill 123") == "skill-123"
    assert slugify("Test v2.0") == "test-v20"


def test_slugify_with_special_chars():
    """Test slugification removes special characters."""
    assert slugify("Test@Skill!") == "testskill"
    assert slugify("Hello & Goodbye") == "hello-goodbye"
    assert slugify("API (v1.0)") == "api-v10"


def test_slugify_with_underscores():
    """Test that underscores are converted to hyphens."""
    assert slugify("my_test_skill") == "my-test-skill"
    assert slugify("test_skill_name") == "test-skill-name"


def test_slugify_multiple_spaces():
    """Test that multiple spaces become single hyphen."""
    assert slugify("My    Test    Skill") == "my-test-skill"


def test_slugify_multiple_hyphens():
    """Test that multiple hyphens are collapsed."""
    assert slugify("my---test---skill") == "my-test-skill"


def test_slugify_leading_trailing():
    """Test that leading/trailing hyphens are removed."""
    assert slugify("-my-skill-") == "my-skill"
    assert slugify("  test skill  ") == "test-skill"


def test_create_skill_template():
    """Test skill template generation."""
    template = create_skill_template("test-skill", "A test skill for testing.")

    # Check YAML frontmatter
    assert "---" in template
    assert "name: test-skill" in template
    assert "description: A test skill for testing." in template

    # Check sections exist
    assert "# Test Skill" in template
    assert "## Purpose" in template
    assert "## When to Use" in template
    assert "## Examples" in template


def test_init_skill_basic(temp_dir):
    """Test basic skill initialization."""
    success = init_skill(
        skill_name="Test Skill",
        description="A test skill for testing.",
        output_dir=temp_dir,
        create_subdirs=True,
        force=False
    )

    assert success

    # Check directory created
    skill_dir = temp_dir / "test-skill"
    assert skill_dir.exists()
    assert skill_dir.is_dir()

    # Check SKILL.md created
    skill_md = skill_dir / "SKILL.md"
    assert skill_md.exists()

    # Check content
    content = skill_md.read_text()
    assert "name: test-skill" in content
    assert "description: A test skill for testing." in content


def test_init_skill_creates_subdirs(temp_dir):
    """Test that subdirectories are created."""
    success = init_skill(
        skill_name="Test Skill",
        description="A test skill.",
        output_dir=temp_dir,
        create_subdirs=True,
        force=False
    )

    assert success

    skill_dir = temp_dir / "test-skill"

    # Check subdirectories exist
    assert (skill_dir / "scripts").exists()
    assert (skill_dir / "references").exists()
    assert (skill_dir / "assets").exists()

    # Check .gitkeep files
    assert (skill_dir / "scripts" / ".gitkeep").exists()
    assert (skill_dir / "references" / ".gitkeep").exists()
    assert (skill_dir / "assets" / ".gitkeep").exists()


def test_init_skill_without_subdirs(temp_dir):
    """Test skill creation without subdirectories."""
    success = init_skill(
        skill_name="Test Skill",
        description="A test skill.",
        output_dir=temp_dir,
        create_subdirs=False,
        force=False
    )

    assert success

    skill_dir = temp_dir / "test-skill"

    # Check subdirectories don't exist
    assert not (skill_dir / "scripts").exists()
    assert not (skill_dir / "references").exists()
    assert not (skill_dir / "assets").exists()


def test_init_skill_existing_directory_no_force(temp_dir):
    """Test that existing directory without force fails."""
    skill_dir = temp_dir / "test-skill"
    skill_dir.mkdir()

    success = init_skill(
        skill_name="Test Skill",
        description="A test skill.",
        output_dir=temp_dir,
        create_subdirs=True,
        force=False
    )

    assert not success


def test_init_skill_existing_directory_with_force(temp_dir):
    """Test that existing directory with force succeeds."""
    skill_dir = temp_dir / "test-skill"
    skill_dir.mkdir()
    (skill_dir / "old_file.txt").write_text("old content")

    success = init_skill(
        skill_name="Test Skill",
        description="A test skill.",
        output_dir=temp_dir,
        create_subdirs=True,
        force=True
    )

    assert success

    # Check SKILL.md was created
    assert (skill_dir / "SKILL.md").exists()


def test_init_skill_invalid_name(temp_dir):
    """Test that completely invalid names are rejected."""
    # A name that slugifies to empty string
    success = init_skill(
        skill_name="!!!",
        description="A test skill.",
        output_dir=temp_dir,
        create_subdirs=True,
        force=False
    )

    assert not success


def test_init_skill_complex_name(temp_dir):
    """Test skill creation with complex name."""
    success = init_skill(
        skill_name="My Web Testing Skill (v2.0)",
        description="An advanced web testing skill.",
        output_dir=temp_dir,
        create_subdirs=True,
        force=False
    )

    assert success

    # Should be slugified to: my-web-testing-skill-v20
    skill_dir = temp_dir / "my-web-testing-skill-v20"
    assert skill_dir.exists()

    # Check YAML has slugified name
    content = (skill_dir / "SKILL.md").read_text()
    assert "name: my-web-testing-skill-v20" in content
