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

## Skill Creation Process (from SKILL.md)

1. **Understand** - Gather concrete examples of how the skill will be used
2. **Plan** - Identify reusable scripts, references, and assets needed
3. **Initialize** - Run `init_skill.py` to generate the skill directory template
4. **Edit** - Implement resources and write SKILL.md body
5. **Package** - Run `package_skill.py` to create distributable .skill file
6. **Iterate** - Refine based on real usage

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

## Packaging for Claude.ai

To create a skill package for Claude.ai upload:
```bash
cd skill-folder/
zip skill-name-skill.zip SKILL.md
```

The .zip should contain only the SKILL.md file for easy import.
