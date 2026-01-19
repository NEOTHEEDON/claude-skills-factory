"""
Tests for package_skill.py script.
"""

import pytest
from pathlib import Path
import sys
import zipfile

# Add scripts directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from package_skill import package_skill


def test_package_skill_basic(sample_skill_dir, temp_dir):
    """Test basic skill packaging."""
    output_file = temp_dir / "test-skill-skill.zip"

    success = package_skill(
        skill_path=sample_skill_dir,
        output_path=output_file,
        validate_first=True,
        include_resources=False,
        force=False
    )

    assert success
    assert output_file.exists()

    # Verify zip contents
    with zipfile.ZipFile(output_file, 'r') as zipf:
        names = zipf.namelist()
        assert 'SKILL.md' in names


def test_package_skill_with_resources(sample_skill_dir, temp_dir):
    """Test packaging with resource directories."""
    output_file = temp_dir / "test-skill-skill.zip"

    success = package_skill(
        skill_path=sample_skill_dir,
        output_path=output_file,
        validate_first=True,
        include_resources=True,
        force=False
    )

    assert success

    # Verify zip contains resources
    with zipfile.ZipFile(output_file, 'r') as zipf:
        names = zipf.namelist()
        assert 'SKILL.md' in names
        assert 'scripts/example.py' in names


def test_package_skill_default_output_name(sample_skill_dir):
    """Test that default output name is skill-name-skill.zip."""
    success = package_skill(
        skill_path=sample_skill_dir,
        output_path=None,  # Use default
        validate_first=True,
        include_resources=False,
        force=False
    )

    assert success

    # Check default name
    expected_output = sample_skill_dir.parent / "test-skill-skill.zip"
    assert expected_output.exists()

    # Clean up
    expected_output.unlink()


def test_package_skill_missing_directory(temp_dir):
    """Test packaging non-existent directory."""
    nonexistent = temp_dir / "nonexistent"

    success = package_skill(
        skill_path=nonexistent,
        output_path=temp_dir / "output.zip",
        validate_first=True,
        include_resources=False,
        force=False
    )

    assert not success


def test_package_skill_missing_skill_md(temp_dir):
    """Test packaging directory without SKILL.md."""
    empty_dir = temp_dir / "empty-skill"
    empty_dir.mkdir()

    success = package_skill(
        skill_path=empty_dir,
        output_path=temp_dir / "output.zip",
        validate_first=True,
        include_resources=False,
        force=False
    )

    assert not success


def test_package_skill_invalid_skill_fails_validation(temp_dir):
    """Test that invalid skill fails packaging."""
    skill_dir = temp_dir / "invalid-skill"
    skill_dir.mkdir()

    # Create SKILL.md with invalid YAML (missing description)
    invalid_yaml = """---
name: invalid-skill
---

# Invalid Skill
"""
    (skill_dir / "SKILL.md").write_text(invalid_yaml)

    success = package_skill(
        skill_path=skill_dir,
        output_path=temp_dir / "output.zip",
        validate_first=True,
        include_resources=False,
        force=False
    )

    assert not success


def test_package_skill_skip_validation(temp_dir):
    """Test packaging with validation skipped."""
    skill_dir = temp_dir / "invalid-skill"
    skill_dir.mkdir()

    # Create SKILL.md with invalid YAML (missing description)
    invalid_yaml = """---
name: invalid-skill
---

# Invalid Skill
"""
    (skill_dir / "SKILL.md").write_text(invalid_yaml)

    success = package_skill(
        skill_path=skill_dir,
        output_path=temp_dir / "output.zip",
        validate_first=False,  # Skip validation
        include_resources=False,
        force=False
    )

    # Should succeed because validation is skipped
    assert success


def test_package_skill_existing_file_no_force(sample_skill_dir, temp_dir):
    """Test that existing output file without force fails."""
    output_file = temp_dir / "test.zip"

    # Create first package
    package_skill(
        skill_path=sample_skill_dir,
        output_path=output_file,
        validate_first=True,
        include_resources=False,
        force=False
    )

    # Try to create again without force
    success = package_skill(
        skill_path=sample_skill_dir,
        output_path=output_file,
        validate_first=True,
        include_resources=False,
        force=False
    )

    assert not success


def test_package_skill_existing_file_with_force(sample_skill_dir, temp_dir):
    """Test that existing output file with force succeeds."""
    output_file = temp_dir / "test.zip"

    # Create first package
    package_skill(
        skill_path=sample_skill_dir,
        output_path=output_file,
        validate_first=True,
        include_resources=False,
        force=False
    )

    # Try to create again with force
    success = package_skill(
        skill_path=sample_skill_dir,
        output_path=output_file,
        validate_first=True,
        include_resources=False,
        force=True
    )

    assert success


def test_package_skill_gitkeep_excluded(sample_skill_dir, temp_dir):
    """Test that .gitkeep files are not included in package."""
    output_file = temp_dir / "test.zip"

    success = package_skill(
        skill_path=sample_skill_dir,
        output_path=output_file,
        validate_first=True,
        include_resources=True,
        force=False
    )

    assert success

    # Check .gitkeep is not in zip
    with zipfile.ZipFile(output_file, 'r') as zipf:
        names = zipf.namelist()
        assert not any('.gitkeep' in name for name in names)


def test_package_skill_empty_subdirs_not_included(sample_skill_dir, temp_dir):
    """Test that empty subdirectories without files are handled."""
    output_file = temp_dir / "test.zip"

    # Remove the example.py file so scripts/ is effectively empty
    (sample_skill_dir / "scripts" / "example.py").unlink()

    success = package_skill(
        skill_path=sample_skill_dir,
        output_path=output_file,
        validate_first=True,
        include_resources=True,
        force=False
    )

    assert success

    # Verify zip only has SKILL.md (and .gitkeep if present)
    with zipfile.ZipFile(output_file, 'r') as zipf:
        names = [n for n in zipf.namelist() if '.gitkeep' not in n]
        assert names == ['SKILL.md']
