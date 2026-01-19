#!/usr/bin/env python3
"""
Package a Claude Skill into a distributable .zip file.

This script:
- Validates the skill before packaging
- Creates a .zip file containing SKILL.md (and optionally other resources)
- Follows naming convention: skill-name-skill.zip
"""

import argparse
import sys
import zipfile
from pathlib import Path
from typing import List

# Import validator from same directory
try:
    from validate_skill import SkillValidator
except ImportError:
    print("Error: Could not import validate_skill module")
    print("Make sure validate_skill.py is in the same directory")
    sys.exit(1)


def package_skill(
    skill_path: Path,
    output_path: Path = None,
    validate_first: bool = True,
    include_resources: bool = False,
    force: bool = False
) -> bool:
    """
    Package a skill into a .zip file.

    Args:
        skill_path: Path to skill directory
        output_path: Output path for .zip file (default: skill-name-skill.zip)
        validate_first: Run validation before packaging
        include_resources: Include scripts/, references/, assets/ directories
        force: Overwrite existing .zip file

    Returns:
        True if successful, False otherwise
    """
    # Check skill directory exists
    if not skill_path.exists():
        print(f"❌ Error: Skill directory not found: {skill_path}")
        return False

    if not skill_path.is_dir():
        print(f"❌ Error: Path is not a directory: {skill_path}")
        return False

    # Check SKILL.md exists
    skill_md = skill_path / "SKILL.md"
    if not skill_md.exists():
        print(f"❌ Error: SKILL.md not found in {skill_path}")
        return False

    # Validate skill first
    if validate_first:
        print("Validating skill before packaging...")
        print("-" * 60)
        validator = SkillValidator(skill_path)
        is_valid = validator.validate()

        if not is_valid:
            print("\n❌ Validation failed. Fix errors before packaging.")
            print("   Use --no-validate to skip validation (not recommended)")
            return False

        if validator.warnings:
            print(f"\n⚠️  Found {len(validator.warnings)} warning(s):")
            for warning in validator.warnings:
                print(f"  - {warning.split(chr(10))[0]}")  # First line only
            response = input("\nContinue packaging? (y/N): ")
            if response.lower() not in ['y', 'yes']:
                print("Packaging cancelled.")
                return False

        print("\n✓ Validation passed")
        print("-" * 60)

    # Determine output path
    if output_path is None:
        skill_name = skill_path.name
        output_path = skill_path.parent / f"{skill_name}-skill.zip"

    # Check if output file exists
    if output_path.exists() and not force:
        print(f"❌ Error: Output file already exists: {output_path}")
        print("   Use --force to overwrite")
        return False

    # Collect files to package
    files_to_package: List[Path] = [skill_md]

    if include_resources:
        # Include optional directories if they exist
        for subdir_name in ['scripts', 'references', 'assets']:
            subdir = skill_path / subdir_name
            if subdir.exists() and subdir.is_dir():
                # Add all files in subdirectory
                for file_path in subdir.rglob('*'):
                    if file_path.is_file() and file_path.name != '.gitkeep':
                        files_to_package.append(file_path)

    # Create zip file
    try:
        with zipfile.ZipFile(output_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file_path in files_to_package:
                # Calculate relative path for zip archive
                arcname = file_path.relative_to(skill_path)
                zipf.write(file_path, arcname)
                print(f"  Added: {arcname}")

        print(f"\n✅ Package created successfully!")
        print(f"   Location: {output_path.absolute()}")
        print(f"   Size: {output_path.stat().st_size:,} bytes")
        print(f"   Files: {len(files_to_package)}")

        if not include_resources:
            print(f"\n💡 Tip: Use --include-resources to bundle scripts/references/assets")

        print(f"\nTo upload to Claude.ai:")
        print(f"  1. Go to claude.ai")
        print(f"  2. Click on your profile → Skills")
        print(f"  3. Upload {output_path.name}")

        return True

    except Exception as e:
        print(f"❌ Error creating package: {e}")
        return False


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Package a Claude Skill into a distributable .zip file",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s my-skill/
  %(prog)s my-skill/ --output my-custom-name.zip
  %(prog)s my-skill/ --include-resources
  %(prog)s my-skill/ --no-validate --force

Packaging process:
  1. Validates skill (can be skipped with --no-validate)
  2. Creates .zip file with SKILL.md (required)
  3. Optionally includes scripts/, references/, assets/ directories
  4. Names file as: skill-name-skill.zip

For Claude.ai upload:
  - Only SKILL.md is required in the .zip
  - Use --include-resources if you need to bundle additional files
        """
    )
    parser.add_argument(
        'skill_path',
        type=Path,
        help='Path to skill directory containing SKILL.md'
    )
    parser.add_argument(
        '--output',
        '-o',
        type=Path,
        help='Output path for .zip file (default: skill-name-skill.zip)'
    )
    parser.add_argument(
        '--include-resources',
        '-r',
        action='store_true',
        help='Include scripts/, references/, assets/ directories in package'
    )
    parser.add_argument(
        '--no-validate',
        action='store_true',
        help='Skip validation before packaging (not recommended)'
    )
    parser.add_argument(
        '--force',
        '-f',
        action='store_true',
        help='Overwrite existing .zip file'
    )

    args = parser.parse_args()

    # Package skill
    success = package_skill(
        skill_path=args.skill_path,
        output_path=args.output,
        validate_first=not args.no_validate,
        include_resources=args.include_resources,
        force=args.force
    )

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
