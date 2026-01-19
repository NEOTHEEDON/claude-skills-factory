#!/usr/bin/env python3
"""
Initialize a new Claude Skill with proper structure and templates.

This script creates a new skill directory with:
- SKILL.md with valid YAML frontmatter
- Optional subdirectories (scripts/, references/, assets/)
- Proper naming conventions (kebab-case)
"""

import argparse
import re
import sys
from pathlib import Path
from datetime import datetime


def slugify(text: str) -> str:
    """Convert text to kebab-case slug."""
    # Convert to lowercase
    text = text.lower()
    # Replace spaces and underscores with hyphens
    text = re.sub(r'[\s_]+', '-', text)
    # Remove any characters that aren't alphanumeric or hyphens
    text = re.sub(r'[^a-z0-9-]', '', text)
    # Remove multiple consecutive hyphens
    text = re.sub(r'-+', '-', text)
    # Strip leading/trailing hyphens
    text = text.strip('-')
    return text


def create_skill_template(name: str, description: str, add_subdirs: bool = True) -> str:
    """Generate SKILL.md template content."""
    return f"""---
name: {name}
description: {description}
---

# {name.replace('-', ' ').title()}

## Purpose

[Describe what this skill does and when Claude should use it]

## When to Use

[Explain the trigger conditions that should activate this skill]

## How It Works

[Describe the workflow or process this skill follows]

## Examples

### Example 1: [Use case name]

[Show a concrete example of using this skill]

## Resources

[If using scripts/, references/, or assets/, describe them here]

## Notes

- Created: {datetime.now().strftime('%Y-%m-%d')}
- Version: 1.0.0

"""


def init_skill(
    skill_name: str,
    description: str,
    output_dir: Path,
    create_subdirs: bool = True,
    force: bool = False
) -> bool:
    """
    Initialize a new skill directory structure.

    Args:
        skill_name: Human-readable skill name (will be slugified)
        description: Skill description for YAML frontmatter
        output_dir: Directory where skill folder will be created
        create_subdirs: Whether to create optional subdirectories
        force: Overwrite existing skill directory

    Returns:
        True if successful, False otherwise
    """
    # Convert name to kebab-case
    slug = slugify(skill_name)

    if not slug:
        print(f"❌ Error: Could not create valid skill name from '{skill_name}'")
        return False

    # Create skill directory path
    skill_dir = output_dir / slug

    # Check if directory already exists
    if skill_dir.exists():
        if not force:
            print(f"❌ Error: Skill directory already exists: {skill_dir}")
            print("   Use --force to overwrite")
            return False
        else:
            print(f"⚠️  Warning: Overwriting existing skill: {skill_dir}")

    # Create skill directory
    try:
        skill_dir.mkdir(parents=True, exist_ok=True)
        print(f"✓ Created skill directory: {skill_dir}")
    except Exception as e:
        print(f"❌ Error creating directory: {e}")
        return False

    # Create SKILL.md
    try:
        skill_md_content = create_skill_template(slug, description)
        skill_md_path = skill_dir / "SKILL.md"
        skill_md_path.write_text(skill_md_content, encoding='utf-8')
        print(f"✓ Created SKILL.md with valid YAML frontmatter")
    except Exception as e:
        print(f"❌ Error creating SKILL.md: {e}")
        return False

    # Create optional subdirectories
    if create_subdirs:
        subdirs = {
            'scripts': 'Executable code (Python, Bash, etc.)',
            'references': 'Documentation loaded as needed',
            'assets': 'Files used in output (templates, icons, fonts)'
        }

        for subdir, purpose in subdirs.items():
            try:
                subdir_path = skill_dir / subdir
                subdir_path.mkdir(exist_ok=True)
                # Create .gitkeep to preserve empty directories
                (subdir_path / '.gitkeep').write_text(f'# {purpose}\n')
                print(f"✓ Created {subdir}/ directory")
            except Exception as e:
                print(f"⚠️  Warning: Could not create {subdir}/: {e}")

    print(f"\n{'='*60}")
    print(f"✅ Skill initialized successfully!")
    print(f"{'='*60}")
    print(f"\nSkill name: {slug}")
    print(f"Location: {skill_dir.absolute()}")
    print(f"\nNext steps:")
    print(f"  1. Edit {skill_dir}/SKILL.md")
    print(f"  2. Add scripts to {skill_dir}/scripts/ (optional)")
    print(f"  3. Add reference docs to {skill_dir}/references/ (optional)")
    print(f"  4. Validate: python scripts/validate_skill.py {skill_dir}")
    print(f"  5. Package: python scripts/package_skill.py {skill_dir}")
    print()

    return True


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Initialize a new Claude Skill with proper structure",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s "My Web Testing Skill" "A skill for testing web applications"
  %(prog)s "Blog Post Writer" "Helps write blog posts" --no-subdirs
  %(prog)s "API Helper" "API integration helper" --output ./custom/path

The skill name will be automatically converted to kebab-case:
  "My Web Testing Skill" → my-web-testing-skill
  "Blog Post Writer" → blog-post-writer
        """
    )
    parser.add_argument(
        'name',
        help='Skill name (will be converted to kebab-case)'
    )
    parser.add_argument(
        'description',
        help='Skill description (10-100 words recommended)'
    )
    parser.add_argument(
        '--output',
        '-o',
        type=Path,
        default=Path.cwd(),
        help='Output directory (default: current directory)'
    )
    parser.add_argument(
        '--no-subdirs',
        action='store_true',
        help='Do not create scripts/, references/, assets/ subdirectories'
    )
    parser.add_argument(
        '--force',
        '-f',
        action='store_true',
        help='Overwrite existing skill directory'
    )

    args = parser.parse_args()

    # Validate description length
    word_count = len(args.description.split())
    if word_count < 10:
        print(f"⚠️  Warning: Description is short ({word_count} words)")
        print("   Recommendation: 10-100 words for clear activation triggers")
    elif word_count > 100:
        print(f"⚠️  Warning: Description is long ({word_count} words)")
        print("   Recommendation: 10-100 words; move details to SKILL.md body")

    # Initialize skill
    success = init_skill(
        skill_name=args.name,
        description=args.description,
        output_dir=args.output,
        create_subdirs=not args.no_subdirs,
        force=args.force
    )

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
