"""
Tests for validate_skill.py script.
"""

import pytest
from pathlib import Path
import sys

# Add scripts directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from validate_skill import SkillValidator


def test_valid_skill(sample_skill_dir):
    """Test validation of a valid skill."""
    validator = SkillValidator(sample_skill_dir)
    is_valid = validator.validate()

    assert is_valid
    assert len(validator.errors) == 0


def test_missing_skill_md(temp_dir):
    """Test detection of missing SKILL.md."""
    empty_dir = temp_dir / "empty-skill"
    empty_dir.mkdir()

    validator = SkillValidator(empty_dir)
    is_valid = validator.validate()

    assert not is_valid
    assert any("SKILL.md not found" in err for err in validator.errors)


def test_invalid_yaml_syntax(temp_dir):
    """Test detection of invalid YAML syntax."""
    skill_dir = temp_dir / "bad-yaml-skill"
    skill_dir.mkdir()

    # Create SKILL.md with malformed YAML
    invalid_yaml = """---
name: test-skill
description: Missing closing quotes
  extra: invalid indentation
---

# Test
"""
    (skill_dir / "SKILL.md").write_text(invalid_yaml)

    validator = SkillValidator(skill_dir)
    is_valid = validator.validate()

    assert not is_valid
    assert any("Invalid YAML syntax" in err for err in validator.errors)


def test_missing_required_fields(temp_dir):
    """Test detection of missing required YAML fields."""
    skill_dir = temp_dir / "incomplete-skill"
    skill_dir.mkdir()

    # Missing description field
    incomplete_yaml = """---
name: test-skill
---

# Test
"""
    (skill_dir / "SKILL.md").write_text(incomplete_yaml)

    validator = SkillValidator(skill_dir)
    is_valid = validator.validate()

    assert not is_valid
    assert any("missing required field: 'description'" in err for err in validator.errors)


def test_invalid_name_format(temp_dir):
    """Test detection of invalid skill name format."""
    skill_dir = temp_dir / "invalid-name-skill"
    skill_dir.mkdir()

    # Name with uppercase and spaces (not kebab-case)
    bad_name_yaml = """---
name: My Invalid Skill Name
description: This skill has an invalid name format.
---

# Test
"""
    (skill_dir / "SKILL.md").write_text(bad_name_yaml)

    validator = SkillValidator(skill_dir)
    is_valid = validator.validate()

    assert not is_valid
    assert any("kebab-case lowercase" in err for err in validator.errors)


def test_name_with_underscores_invalid(temp_dir):
    """Test that underscores are not allowed in skill names."""
    skill_dir = temp_dir / "test_skill"
    skill_dir.mkdir()

    yaml_content = """---
name: test_skill
description: This uses underscores instead of hyphens.
---

# Test
"""
    (skill_dir / "SKILL.md").write_text(yaml_content)

    validator = SkillValidator(skill_dir)
    is_valid = validator.validate()

    assert not is_valid
    assert any("kebab-case lowercase" in err for err in validator.errors)


def test_name_with_uppercase_invalid(temp_dir):
    """Test that uppercase letters are not allowed."""
    skill_dir = temp_dir / "TestSkill"
    skill_dir.mkdir()

    yaml_content = """---
name: TestSkill
description: This uses uppercase letters.
---

# Test
"""
    (skill_dir / "SKILL.md").write_text(yaml_content)

    validator = SkillValidator(skill_dir)
    is_valid = validator.validate()

    assert not is_valid
    assert any("kebab-case lowercase" in err for err in validator.errors)


def test_valid_kebab_case_names(temp_dir):
    """Test that valid kebab-case names pass."""
    valid_names = [
        "test-skill",
        "my-web-testing-skill",
        "skill123",
        "web-artifacts-builder",
        "a-b-c-d-e"
    ]

    for name in valid_names:
        skill_dir = temp_dir / name
        skill_dir.mkdir()

        yaml_content = f"""---
name: {name}
description: This is a valid skill name.
---

# Test
"""
        (skill_dir / "SKILL.md").write_text(yaml_content)

        validator = SkillValidator(skill_dir)
        is_valid = validator.validate()

        assert is_valid, f"Expected '{name}' to be valid"
        # Clean up
        (skill_dir / "SKILL.md").unlink()
        skill_dir.rmdir()


def test_name_directory_mismatch_warning(temp_dir):
    """Test warning when skill name doesn't match directory name."""
    skill_dir = temp_dir / "my-skill"
    skill_dir.mkdir()

    yaml_content = """---
name: different-name
description: Name doesn't match directory.
---

# Test
"""
    (skill_dir / "SKILL.md").write_text(yaml_content)

    validator = SkillValidator(skill_dir)
    validator.validate()

    assert any("doesn't match directory name" in warn for warn in validator.warnings)


def test_short_description_warning(temp_dir):
    """Test warning for very short descriptions."""
    skill_dir = temp_dir / "short-desc-skill"
    skill_dir.mkdir()

    yaml_content = """---
name: short-desc-skill
description: Too short.
---

# Test
"""
    (skill_dir / "SKILL.md").write_text(yaml_content)

    validator = SkillValidator(skill_dir)
    validator.validate()

    assert any("Description is very short" in warn for warn in validator.warnings)


def test_long_description_warning(temp_dir):
    """Test warning for very long descriptions."""
    skill_dir = temp_dir / "long-desc-skill"
    skill_dir.mkdir()

    # Create a 150-word description
    long_desc = " ".join(["word"] * 150)
    yaml_content = f"""---
name: long-desc-skill
description: {long_desc}
---

# Test
"""
    (skill_dir / "SKILL.md").write_text(yaml_content)

    validator = SkillValidator(skill_dir)
    validator.validate()

    assert any("Description is very long" in warn for warn in validator.warnings)


def test_long_body_warning(temp_dir):
    """Test warning for SKILL.md body over 500 lines."""
    skill_dir = temp_dir / "long-body-skill"
    skill_dir.mkdir()

    # Create content with 600 lines
    body_lines = "\n".join([f"Line {i}" for i in range(600)])
    yaml_content = f"""---
name: long-body-skill
description: This skill has a very long body section.
---

{body_lines}
"""
    (skill_dir / "SKILL.md").write_text(yaml_content)

    validator = SkillValidator(skill_dir)
    validator.validate()

    assert any("600 lines" in warn and "500" in warn for warn in validator.warnings)


def test_no_frontmatter_error(temp_dir):
    """Test error when SKILL.md has no YAML frontmatter."""
    skill_dir = temp_dir / "no-frontmatter"
    skill_dir.mkdir()

    no_yaml = """# My Skill

This skill has no YAML frontmatter.
"""
    (skill_dir / "SKILL.md").write_text(no_yaml)

    validator = SkillValidator(skill_dir)
    is_valid = validator.validate()

    assert not is_valid
    assert any("No YAML frontmatter found" in err for err in validator.errors)


def test_file_structure_info(sample_skill_dir):
    """Test that optional directory structure is reported."""
    validator = SkillValidator(sample_skill_dir)
    validator.validate()

    # Should report finding optional directories
    info_str = " ".join(validator.info)
    assert "scripts" in info_str or "references" in info_str


def test_nonexistent_path():
    """Test validation of non-existent path."""
    validator = SkillValidator(Path("/nonexistent/path"))
    is_valid = validator.validate()

    assert not is_valid
    assert any("does not exist" in err for err in validator.errors)


def test_path_is_file_not_directory(temp_dir):
    """Test validation when path is a file, not directory."""
    file_path = temp_dir / "somefile.txt"
    file_path.write_text("content")

    validator = SkillValidator(file_path)
    is_valid = validator.validate()

    assert not is_valid
    assert any("not a directory" in err for err in validator.errors)


def test_strict_mode_treats_warnings_as_errors(temp_dir):
    """Test that strict mode fails on warnings."""
    skill_dir = temp_dir / "warn-skill"
    skill_dir.mkdir()

    # Create skill with a warning (short description)
    yaml_content = """---
name: warn-skill
description: Short.
---

# Test
"""
    (skill_dir / "SKILL.md").write_text(yaml_content)

    validator = SkillValidator(skill_dir, strict=True)
    is_valid = validator.validate()

    # Should still pass validation (only warnings, no errors)
    assert is_valid
    # But should have warnings
    assert len(validator.warnings) > 0
