# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Purpose

This is a Claude Skills Factory - a collection of documentation and examples for creating Claude Skills. Skills are modular packages that extend Claude's capabilities with specialized knowledge, workflows, and tool integrations.

## Skills Optimizer Agent

When creating or reviewing skills in Claude Code, use the `skills-optimizer` subagent to ensure token efficiency and production readiness. Invoke it:
- After drafting any skill's SKILL.md file
- When reviewing existing skills for optimization opportunities
- When auditing tool usage patterns within skills
- When refactoring verbose skills to reduce token consumption

## Key Files

- **SKILLS_FACTORY_GENERATOR_PROMPT.md** - Generator template for creating new skills with all required components
- **Claude Skills Examples/** - Example skills demonstrating different patterns:
  - `Web Artifacts.md` - React/TypeScript frontend artifact builder with shadcn/ui
  - `Web Testing.md` - Playwright-based web testing toolkit
  - `Theme Factory.md` - Theme application for artifacts
  - `Slack Gif Creator.md` - Animated GIF creation for Slack
  - `MCP Server Development.md` - Guide for building MCP servers
- **wholesale-discovery-agent/** - Advanced example with MCP integration (Firecrawl, Google Sheets)
- **Claude Skills Bank/** - Pre-built skills ready for import (.zip files)

## Skill Structure

Every skill requires:
```
skill-name/
├── SKILL.md (required - with YAML frontmatter: name, description)
└── Optional resources:
    ├── scripts/      - Executable code (Python/Bash/etc.)
    ├── references/   - Documentation loaded as needed
    └── assets/       - Files used in output (templates, icons, fonts)
```

## SKILL.md Naming Requirements

The `name` field in YAML frontmatter must follow these rules for Claude.ai upload:

- **Only lowercase letters, numbers, and hyphens** allowed
- **Must be kebab-case** (e.g., `blog-post-architect`, `content-analyzer`)
- **Must match the folder name** exactly

```yaml
---
name: my-skill-name          # kebab-case, lowercase only
description: What this skill does and when to use it.
---

# My Skill Name              # H1 can use title case for display
```

**Invalid names:** `My Skill`, `my_skill`, `MySkill`, `MY-SKILL`

## Skill Creation Process

1. **Understand** - Gather concrete examples of how the skill will be used
2. **Plan** - Identify reusable scripts, references, and assets needed
3. **Initialize** - Run `python scripts/init_skill.py "Skill Name" "Description"` to generate the skill directory template
4. **Edit** - Implement resources and write SKILL.md body
5. **Validate** - Run `python scripts/validate_skill.py skill-name/` to check for errors
6. **Package** - Run `python scripts/package_skill.py skill-name/` to create distributable .zip file
7. **Iterate** - Refine based on real usage

## Automation Scripts

The `scripts/` directory contains automation tools for skill creation:

### init_skill.py
```bash
python scripts/init_skill.py "My Web Testing Skill" "A skill for testing web applications"
```
- Automatically converts names to kebab-case (my-web-testing-skill)
- Creates proper directory structure with SKILL.md template
- Generates scripts/, references/, assets/ subdirectories
- Includes valid YAML frontmatter

### validate_skill.py
```bash
python scripts/validate_skill.py my-skill/
```
- Validates YAML frontmatter syntax and required fields
- Checks naming conventions (kebab-case, lowercase only)
- Verifies name matches directory name
- Warns about description length (recommends 10-100 words)
- Checks SKILL.md body length (recommends under 500 lines)
- Estimates token count
- Validates referenced files exist

### package_skill.py
```bash
python scripts/package_skill.py my-skill/
python scripts/package_skill.py my-skill/ --include-resources  # Include scripts/references/assets
```
- Validates skill before packaging
- Creates properly named .zip file (skill-name-skill.zip)
- Optionally includes resource directories
- Ready for upload to Claude.ai

## Core Principles for Skill Design

1. **Concise is key** - Only include information Claude doesn't already know; challenge each piece: "Does this justify its token cost?"
2. **Progressive disclosure** - Keep SKILL.md under 500 lines; use three-level loading (metadata ~100 words → body <5k words → bundled resources as needed)
3. **Set appropriate freedom** - Match specificity to task fragility:
   - High freedom (text instructions) for heuristic tasks with multiple valid approaches
   - Medium freedom (pseudocode/parameterized scripts) for preferred patterns with variation
   - Low freedom (specific scripts) for fragile, error-prone operations
4. **Description is critical** - The YAML `description` field triggers skill activation; include all "when to use" information there, not in the body
5. **Avoid duplication** - Information lives in either SKILL.md or reference files, not both

## MCP Integration Pattern

When skills use MCP tools (like Firecrawl or Google Sheets), follow this critical pattern:
- MCP tools MUST be called directly by Claude, never from bash scripts
- bash_tool can only process data AFTER MCP returns results
- Network calls from within bash_tool Python scripts will fail

## Testing

### Running Tests

Install dependencies:
```bash
pip install -r requirements-dev.txt
```

Run all tests:
```bash
pytest
```

Run tests with coverage:
```bash
pytest --cov=scripts --cov="Claude Skills Examples" --cov-report=term-missing
```

Run specific test file:
```bash
pytest tests/test_validate_skill.py
pytest tests/test_utilities.py -v
```

### Test Organization

- `tests/test_validate_skill.py` - Tests for skill validation
- `tests/test_init_skill.py` - Tests for skill initialization
- `tests/test_package_skill.py` - Tests for skill packaging
- `tests/test_utilities.py` - Tests for OOXML XML editor utility
- `tests/test_recalc.py` - Tests for Excel recalculation utility
- `tests/test_convert_pdf_to_images.py` - Tests for PDF conversion utility

### Coverage Targets

- Automation scripts (init, package, validate): 85%+
- Utility scripts (utilities.py, recalc.py, convert_pdf_to_images.py): 75%+

## Packaging for Claude.ai

To create a skill package for Claude.ai upload:
```bash
# Automated (recommended):
python scripts/package_skill.py skill-name/

# Manual (if needed):
cd skill-folder/
zip skill-name-skill.zip SKILL.md
```

The .zip should contain only the SKILL.md file for easy import (unless you specifically need to bundle resources).
