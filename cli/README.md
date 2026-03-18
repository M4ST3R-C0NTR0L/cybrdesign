# CybrDesign CLI

> AI-powered design system generator for coding assistants

⚡ **CybrDesign** by **Cybrflux** — A modern CLI tool that installs design system skills for AI coding assistants like Claude Code, Cursor, Windsurf, and more.

## Features

- 🎨 **16 AI Platform Support** — Claude, Cursor, Windsurf, Copilot, Kiro, Roo Code, Codex, Gemini, and more
- 🔍 **Project Scanning** — Analyze existing projects for design tokens and improvements
- 📤 **Multiple Export Formats** — Tailwind CSS, CSS variables, JSON
- 👁️ **Visual Previews** — Generate HTML previews of your design system
- 🔄 **Auto-Updates** — Keep your skill installation up to date

## Installation

```bash
npm install -g cybrdesign
```

## Quick Start

```bash
# Install for your AI platform (auto-detects)
cybrdesign init

# Or specify a platform
cybrdesign init --ai claude

# Scan your existing project
cybrdesign scan

# Export design tokens
cybrdesign export --format tailwind

# Generate visual preview
cybrdesign preview
```

## Supported Platforms

| Platform | Command |
|----------|---------|
| Claude Code | `cybrdesign init --ai claude` |
| Cursor | `cybrdesign init --ai cursor` |
| Windsurf | `cybrdesign init --ai windsurf` |
| GitHub Copilot | `cybrdesign init --ai copilot` |
| Kiro | `cybrdesign init --ai kiro` |
| Roo Code | `cybrdesign init --ai roocode` |
| Codex | `cybrdesign init --ai codex` |
| Gemini | `cybrdesign init --ai gemini` |
| Trae | `cybrdesign init --ai trae` |
| OpenCode | `cybrdesign init --ai opencode` |
| Continue | `cybrdesign init --ai continue` |
| CodeBuddy | `cybrdesign init --ai codebuddy` |
| Droid | `cybrdesign init --ai droid` |
| Antigravity | `cybrdesign init --ai antigravity` |
| Qoder | `cybrdesign init --ai qoder` |
| OpenClaw | `cybrdesign init --ai openclaw` |

## Commands

### `init`

Install CybrDesign skill for your AI coding assistant.

```bash
cybrdesign init [options]

Options:
  -a, --ai <platform>  Target AI platform
  -f, --force          Overwrite existing installation
```

### `scan`

Analyze existing projects for design tokens and improvement opportunities.

```bash
cybrdesign scan [options]

Options:
  -d, --dir <path>       Project directory (default: ".")
  -o, --output <format>  Output format: table, json, markdown (default: "table")
  --fix                  Auto-fix issues where possible
```

### `export`

Export design system in various formats.

```bash
cybrdesign export [options]

Options:
  -f, --format <format>  Export format: tailwind, css, json (required)
  -o, --output <path>    Output file path
  --theme <name>         Theme to export (default: "default")
```

### `preview`

Generate and open HTML preview of your design system.

```bash
cybrdesign preview [options]

Options:
  -o, --output <path>  Output HTML file (default: "./cybrdesign-preview.html")
  --no-open            Do not open browser automatically
```

### `update`

Update CybrDesign to the latest version.

```bash
cybrdesign update [options]

Options:
  --check  Check for updates without installing
```

## Development

```bash
# Clone the repository
git clone https://github.com/cybrflux/cybrdesign.git
cd cybrdesign/cli

# Install dependencies
npm install

# Build
npm run build

# Watch mode
npm run dev

# Link for local testing
npm link
```

## Project Structure

```
cli/
├── src/
│   ├── index.ts           # Entry point
│   ├── commands/          # CLI commands
│   │   ├── init.ts
│   │   ├── update.ts
│   │   ├── scan.ts
│   │   ├── export.ts
│   │   └── preview.ts
│   ├── utils/             # Utilities
│   │   ├── template.ts
│   │   ├── detect.ts
│   │   ├── logger.ts
│   │   └── github.ts
│   └── types/             # TypeScript types
│       └── index.ts
├── templates/
│   ├── skill/             # SKILL.md template
│   └── platforms/         # Platform configs (16 platforms)
├── data/                  # Design token data
└── scripts/               # Generator scripts
```

## Design System Features

### Color System
- 11-shade primary palette (50-950)
- 11-shade neutral grays
- Semantic colors (success, warning, danger, info)
- Automatic contrast compliance

### Typography
- Inter font family
- 8 size steps with calculated line heights
- Multiple font weights

### Spacing
- 4px base unit
- 24 standard steps
- Half-steps for fine-tuning

## License

MIT © Cybrflux

---

Made with ⚡ by [Cybrflux](https://cybrflux.dev)
