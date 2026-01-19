#!/usr/bin/env python3
"""
Validate Claude Skills for correctness and best practices.

This script checks:
- YAML frontmatter syntax and required fields
- Naming conventions (kebab-case, lowercase)
- File structure and required files
- Token count estimates
- Description quality
- Reference file existence
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple, Optional

try:
    import yaml
except ImportError:
    print("Error: PyYAML not installed. Run: pip install PyYAML")
    sys.exit(1)

try:
    import tiktoken
except ImportError:
    tiktoken = None
    print("Warning: tiktoken not installed. Token counting disabled. Run: pip install tiktoken")


class SkillValidator:
    """Validates Claude Skills for correctness and best practices."""

    def __init__(self, skill_path: Path, strict: bool = False):
        self.skill_path = skill_path
        self.strict = strict
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.info: List[str] = []

    def validate(self) -> bool:
        """Run all validation checks. Returns True if valid."""
        self.errors.clear()
        self.warnings.clear()
        self.info.clear()

        # Check path exists
        if not self.skill_path.exists():
            self.errors.append(f"Path does not exist: {self.skill_path}")
            return False

        if not self.skill_path.is_dir():
            self.errors.append(f"Path is not a directory: {self.skill_path}")
            return False

        # Run validation checks
        self._check_skill_md_exists()
        if self.skill_path / "SKILL.md" not in []:  # Always exists if we got here
            skill_md = self.skill_path / "SKILL.md"
            if skill_md.exists():
                content = skill_md.read_text(encoding='utf-8')
                frontmatter, body = self._extract_frontmatter(content)

                if frontmatter is not None:
                    self._validate_yaml_frontmatter(frontmatter)
                    self._check_naming_conventions(frontmatter)
                    self._check_description_quality(frontmatter)

                self._check_file_structure()
                self._check_body_length(body)
                self._estimate_token_count(content)
                self._check_referenced_files(body)

        return len(self.errors) == 0

    def _check_skill_md_exists(self) -> None:
        """Check that SKILL.md exists."""
        skill_md = self.skill_path / "SKILL.md"
        if not skill_md.exists():
            self.errors.append("SKILL.md not found")
        else:
            self.info.append(f"Found SKILL.md ({skill_md.stat().st_size} bytes)")

    def _extract_frontmatter(self, content: str) -> Tuple[Optional[Dict], str]:
        """Extract YAML frontmatter from SKILL.md content."""
        # Match YAML frontmatter between --- delimiters
        pattern = r'^---\s*\n(.*?)\n---\s*\n(.*)$'
        match = re.match(pattern, content, re.DOTALL)

        if not match:
            self.errors.append("No YAML frontmatter found (must start with --- and end with ---)")
            return None, content

        yaml_str = match.group(1)
        body = match.group(2)

        try:
            frontmatter = yaml.safe_load(yaml_str)
            if not isinstance(frontmatter, dict):
                self.errors.append("YAML frontmatter must be a dictionary")
                return None, body
            return frontmatter, body
        except yaml.YAMLError as e:
            self.errors.append(f"Invalid YAML syntax: {e}")
            return None, body

    def _validate_yaml_frontmatter(self, frontmatter: Dict) -> None:
        """Validate YAML frontmatter required fields."""
        # Check required fields
        if 'name' not in frontmatter:
            self.errors.append("YAML frontmatter missing required field: 'name'")

        if 'description' not in frontmatter:
            self.errors.append("YAML frontmatter missing required field: 'description'")

        # Check field types
        if 'name' in frontmatter and not isinstance(frontmatter['name'], str):
            self.errors.append("YAML field 'name' must be a string")

        if 'description' in frontmatter and not isinstance(frontmatter['description'], str):
            self.errors.append("YAML field 'description' must be a string")

    def _check_naming_conventions(self, frontmatter: Dict) -> None:
        """Check that skill name follows kebab-case conventions."""
        if 'name' not in frontmatter:
            return

        name = frontmatter['name']

        # Check kebab-case pattern
        kebab_case_pattern = r'^[a-z0-9]+(-[a-z0-9]+)*$'
        if not re.match(kebab_case_pattern, name):
            self.errors.append(
                f"Skill name must be kebab-case lowercase (only a-z, 0-9, hyphens)\n"
                f"  Found: '{name}'\n"
                f"  Example valid names: 'my-skill', 'web-testing', 'skill-123'"
            )

        # Check name matches directory name
        dir_name = self.skill_path.name
        if name != dir_name:
            self.warnings.append(
                f"Skill name doesn't match directory name\n"
                f"  Directory: '{dir_name}'\n"
                f"  YAML name: '{name}'"
            )

    def _check_description_quality(self, frontmatter: Dict) -> None:
        """Check description quality and length."""
        if 'description' not in frontmatter:
            return

        description = frontmatter['description']
        word_count = len(description.split())

        if word_count < 10:
            self.warnings.append(
                f"Description is very short ({word_count} words)\n"
                f"  Recommendation: 10-100 words to clearly explain when skill should activate\n"
                f"  Current: '{description}'"
            )
        elif word_count > 100:
            self.warnings.append(
                f"Description is very long ({word_count} words)\n"
                f"  Recommendation: 10-100 words for concise activation trigger\n"
                f"  Tip: Move detailed info to SKILL.md body"
            )
        else:
            self.info.append(f"Description length: {word_count} words (good)")

    def _check_file_structure(self) -> None:
        """Check for recommended directory structure."""
        # Optional but recommended directories
        optional_dirs = {
            'scripts': 'Executable code (Python/Bash/etc.)',
            'references': 'Documentation loaded as needed',
            'assets': 'Files used in output (templates, icons, fonts)'
        }

        found_dirs = []
        for dir_name, purpose in optional_dirs.items():
            dir_path = self.skill_path / dir_name
            if dir_path.exists() and dir_path.is_dir():
                file_count = len(list(dir_path.iterdir()))
                found_dirs.append(f"{dir_name}/ ({file_count} files)")

        if found_dirs:
            self.info.append(f"Found optional directories: {', '.join(found_dirs)}")

    def _check_body_length(self, body: str) -> None:
        """Check SKILL.md body length."""
        lines = body.strip().split('\n')
        line_count = len(lines)

        if line_count > 500:
            self.warnings.append(
                f"SKILL.md body is {line_count} lines (recommendation: under 500)\n"
                f"  Tip: Consider moving content to reference files for progressive disclosure"
            )
        else:
            self.info.append(f"Body length: {line_count} lines (good)")

    def _estimate_token_count(self, content: str) -> None:
        """Estimate token count for the skill."""
        if tiktoken is None:
            self.info.append("Token counting skipped (tiktoken not installed)")
            return

        try:
            # Use cl100k_base encoding (used by Claude)
            enc = tiktoken.get_encoding("cl100k_base")
            token_count = len(enc.encode(content))

            # Rough word estimate (1 token ≈ 0.75 words)
            word_estimate = int(token_count * 0.75)

            self.info.append(f"Estimated tokens: {token_count} (~{word_estimate} words)")

            # Warn if approaching 5k word limit
            if word_estimate > 4000:
                self.warnings.append(
                    f"Skill is approaching 5k word limit ({word_estimate} estimated words)\n"
                    f"  Recommendation: Move content to reference files"
                )
        except Exception as e:
            self.warnings.append(f"Could not estimate token count: {e}")

    def _check_referenced_files(self, body: str) -> None:
        """Check that referenced files exist."""
        # Look for markdown links and common file references
        # Patterns: [text](path) or mentions of scripts/references/assets
        link_pattern = r'\[([^\]]+)\]\(([^\)]+)\)'
        matches = re.findall(link_pattern, body)

        missing_files = []
        for text, path in matches:
            # Skip URLs
            if path.startswith(('http://', 'https://', '#')):
                continue

            file_path = self.skill_path / path
            if not file_path.exists():
                missing_files.append(path)

        if missing_files:
            self.warnings.append(
                f"Referenced files not found:\n" +
                "\n".join(f"  - {f}" for f in missing_files)
            )

    def print_report(self) -> None:
        """Print validation report."""
        print(f"\n{'='*60}")
        print(f"Skill Validation Report: {self.skill_path.name}")
        print(f"{'='*60}\n")

        if self.errors:
            print(f"❌ ERRORS ({len(self.errors)}):")
            for error in self.errors:
                print(f"  {error}\n")

        if self.warnings:
            print(f"⚠️  WARNINGS ({len(self.warnings)}):")
            for warning in self.warnings:
                print(f"  {warning}\n")

        if self.info:
            print(f"ℹ️  INFO ({len(self.info)}):")
            for info in self.info:
                print(f"  {info}")

        print(f"\n{'='*60}")
        if self.errors:
            print("❌ VALIDATION FAILED")
        else:
            print("✅ VALIDATION PASSED")
        print(f"{'='*60}\n")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Validate Claude Skills for correctness and best practices",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s my-skill/
  %(prog)s my-skill/ --strict
  %(prog)s wholesale-discovery-agent/

Exit codes:
  0 - Validation passed
  1 - Validation failed (errors found)
  2 - Invalid usage
        """
    )
    parser.add_argument(
        'skill_path',
        type=Path,
        help='Path to skill directory containing SKILL.md'
    )
    parser.add_argument(
        '--strict',
        action='store_true',
        help='Treat warnings as errors'
    )

    args = parser.parse_args()

    # Validate skill
    validator = SkillValidator(args.skill_path, strict=args.strict)
    is_valid = validator.validate()

    # Print report
    validator.print_report()

    # Exit with appropriate code
    if not is_valid:
        sys.exit(1)
    elif args.strict and validator.warnings:
        print("❌ STRICT MODE: Warnings treated as errors")
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == '__main__':
    main()
