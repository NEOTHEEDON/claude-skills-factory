# Claude Skills Factory

A collection of documentation, examples, and ready-to-use skills for extending Claude's capabilities.

## What Are Claude Skills?

Skills are modular packages that make Claude better at specialized tasks. They include instructions, scripts, and resources that Claude loads only when relevant to your task.

**Key benefits:**
- **Composable** - Skills stack together automatically
- **Portable** - Build once, use across Claude apps, Claude Code, and API
- **Efficient** - Only loads what's needed, when it's needed

## Repository Contents

### Generator Template
- **[SKILLS_FACTORY_GENERATOR_PROMPT.md](SKILLS_FACTORY_GENERATOR_PROMPT.md)** - Complete template for creating new skills

### Example Skills
Located in `Claude Skills Examples/`:
- **Web Artifacts** - React/TypeScript frontend builder with shadcn/ui
- **Web Testing** - Playwright-based web testing toolkit
- **Theme Factory** - Theme application for artifacts
- **Slack Gif Creator** - Animated GIF creation for Slack
- **MCP Server Development** - Guide for building MCP servers

### Ready-to-Use Skills
Located in `Claude Skills Bank/`:
- `academic-humanizer-skill.zip`
- `blog-post-architect-skill.zip`
- `content-performance-analyzer-skill.zip`
- `social-caption-crafter-skill.zip`

### Advanced Example
- **[wholesale-discovery-agent/](wholesale-discovery-agent/)** - Full skill with MCP integration (Firecrawl, Google Sheets)

## Skill Structure

Every skill requires a `SKILL.md` file with YAML frontmatter:

```
skill-name/
├── SKILL.md (required)
└── Optional resources:
    ├── scripts/      - Python/Bash code
    ├── references/   - Documentation
    └── assets/       - Templates, icons, fonts
```

### SKILL.md Format

```yaml
---
name: my-skill-name          # kebab-case, lowercase only
description: What this skill does and when to use it.
---

# My Skill Name

Instructions and content here...
```

**Naming rules:**
- Only lowercase letters, numbers, and hyphens
- Must be kebab-case (e.g., `blog-post-architect`)
- Must match the folder name

## Creating a Skill

1. **Understand** - Gather examples of how the skill will be used
2. **Plan** - Identify scripts, references, and assets needed
3. **Initialize** - Create the skill directory structure
4. **Edit** - Write the SKILL.md and implement resources
5. **Package** - Create a `.zip` for distribution
6. **Iterate** - Refine based on real usage

## Packaging for Claude.ai

```bash
cd skill-folder/
zip skill-name-skill.zip SKILL.md
```

Upload the `.zip` file to Claude.ai to use your skill.

## Core Design Principles

1. **Concise is key** - Only include what Claude doesn't already know
2. **Progressive disclosure** - Keep SKILL.md under 500 lines
3. **Description is critical** - The YAML `description` triggers skill activation
4. **Avoid duplication** - Information lives in one place only

## Resources

- [Claude Skills Documentation](https://docs.claude.com/en/docs/claude-code/skills)
- [Skills Blog Post](https://www.claude.com/blog/skills)
- [Official Skills Repository](https://github.com/anthropics/skills)

## License

This project is for educational and personal use with Claude AI.
