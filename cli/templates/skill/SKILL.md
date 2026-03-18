# CybrDesign

AI-powered design system generator for coding assistants.

## Overview

CybrDesign generates comprehensive, production-ready design systems with:

- 🎨 **Intelligent Color Palettes** — Accessible, harmonious color systems
- 📐 **Consistent Spacing Scales** — 4px-based spacing that just works
- ✍️ **Typography Hierarchies** — Readable, scalable type systems
- 🎯 **Accessibility Compliance** — WCAG 2.1 AA by default
- ⚡ **Framework Integrations** — Tailwind, CSS, JSON exports

## Quick Start

```bash
# Install for your AI platform
cybrdesign init --ai claude

# Scan your existing project
cybrdesign scan

# Export design tokens
cybrdesign export --format tailwind

# Generate visual preview
cybrdesign preview
```

## Commands

### `cybrdesign init`
Install CybrDesign skill for your AI coding assistant. Auto-detects installed platforms.

**Options:**
- `-a, --ai <platform>` — Target AI platform
- `-f, --force` — Overwrite existing installation

**Supported Platforms:**
- Claude Code (`.claude/`)
- Cursor (`.cursor/`)
- Windsurf (`.windsurf/`)
- GitHub Copilot (`.github/copilot/`)
- Kiro (`.kiro/`)
- Roo Code (`.roo/`)
- Codex (`.codex/`)
- Qoder (`.qoder/`)
- Gemini (`.gemini/`)
- Trae (`.trae/`)
- OpenCode (`.opencode/`)
- Continue (`.continue/`)
- CodeBuddy (`.codebuddy/`)
- Droid (`.droid/`)
- Antigravity (`.antigravity/`)
- OpenClaw (`.openclaw/`)

### `cybrdesign scan`
Analyze existing projects for design tokens, patterns, and improvement opportunities.

**Options:**
- `-d, --dir <path>` — Project directory (default: `.`)
- `-o, --output <format>` — Output format: `table`, `json`, `markdown`
- `--fix` — Auto-fix issues where possible

### `cybrdesign export`
Export design system in various formats.

**Options:**
- `-f, --format <format>` — Required. `tailwind`, `css`, or `json`
- `-o, --output <path>` — Output file path
- `--theme <name>` — Theme to export (default: `default`)

### `cybrdesign preview`
Generate a static HTML preview of the design system with color swatches, typography, and components.

**Options:**
- `-o, --output <path>` — Output file (default: `./cybrdesign-preview.html`)
- `--no-open` — Don't open browser automatically

### `cybrdesign update`
Update CybrDesign to the latest version.

**Options:**
- `--check` — Check for updates without installing

## Design System Features

### Color System
- 11-shade primary palette (50-950)
- 11-shade neutral grays
- Semantic colors (success, warning, danger, info)
- Automatic contrast ratio compliance
- Dark mode support

### Typography
- Inter font family (sans-serif)
- JetBrains Mono (monospace)
- 8 size steps with calculated line heights
- 4 font weights (normal, medium, semibold, bold)

### Spacing
- 4px base unit
- 13 standard steps (0-24)
- Half-steps for fine-tuning
- Consistent across all components

### Shadows & Effects
- 4 shadow depths (sm, md, lg, xl)
- Soft glow effects
- Smooth transitions
- CSS custom properties

## Examples

### Generate a color palette

```
User: "Create a modern SaaS color palette"
AI: "Here's your CybrDesign palette:
- Primary: Sky blue (#0ea5e9) — trust, clarity
- Secondary: Violet (#8b5cf6) — creativity, premium
- Success: Emerald (#22c55e)
- Warning: Amber (#f59e0b)
- Danger: Rose (#ef4444)"
```

### Export to Tailwind

```bash
cybrdesign export --format tailwind --output tailwind.config.ts
```

Generates a complete Tailwind configuration with:
- Custom color palette
- Extended spacing scale
- Typography settings
- Animation keyframes
- Plugin configurations

### Scan existing project

```bash
cybrdesign scan --dir ./my-project --output table
```

Analyzes:
- package.json dependencies
- Tailwind configuration
- CSS custom properties
- Color usage patterns
- Accessibility issues

## Best Practices

1. **Always scan first** — Understand your current setup before making changes
2. **Export before modifying** — Keep a reference of generated tokens
3. **Use preview** — Visual verification before implementation
4. **Check accessibility** — Verify contrast ratios meet WCAG standards

## Configuration

Platform-specific configurations are stored in:

```
~/.<platform>/cybrdesign/
├── SKILL.md          # AI assistant instructions
├── platform.json     # Platform configuration
├── data/            # Design tokens data
└── scripts/         # Generator scripts
```

## Troubleshooting

**Installation fails:**
```bash
cybrdesign init --ai <platform> --force
```

**Unknown platform:**
```bash
cybrdesign init  # Interactive selection
```

**Update issues:**
```bash
npm uninstall -g cybrdesign
npm install -g cybrdesign
```

## Resources

- GitHub: https://github.com/cybrflux/cybrdesign
- Issues: https://github.com/cybrflux/cybrdesign/issues
- Documentation: https://cybrflux.dev/cybrdesign

---

Made with ⚡ by Cybrflux
