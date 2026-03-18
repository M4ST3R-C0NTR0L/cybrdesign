import fs from 'fs';
import path from 'path';
import type { AIPlatform } from '../types/index.js';

export const platforms: AIPlatform[] = [
  {
    id: 'claude',
    name: 'Claude Code',
    description: 'Anthropic\'s Claude Code CLI',
    installPath: '.claude/skills/cybrdesign/',
    skillFilename: 'SKILL.md',
    supportsQuickRef: true,
    frontmatter: '---\nname: CybrDesign\ndescription: AI-powered design system generator\nversion: 1.0.0\n---',
    configFiles: ['claude.json']
  },
  {
    id: 'cursor',
    name: 'Cursor',
    description: 'Cursor IDE with AI-powered coding',
    installPath: '.cursor/rules/',
    skillFilename: 'cybrdesign.mdc',
    supportsQuickRef: true,
    frontmatter: '---\ndescription: CybrDesign - AI-powered design system\nglobs: ["**/*.{css,scss,tsx,jsx,vue,svelte}"]\nalwaysApply: false\n---',
    configFiles: ['cursor.json']
  },
  {
    id: 'windsurf',
    name: 'Windsurf',
    description: 'Codeium\'s Windsurf IDE',
    installPath: '.windsurf/rules/',
    skillFilename: 'cybrdesign.md',
    supportsQuickRef: true,
    frontmatter: '---\nname: CybrDesign\ntype: rule\ndescription: AI-powered design system generator\n---',
    configFiles: ['windsurf.json']
  },
  {
    id: 'antigravity',
    name: 'Antigravity',
    description: 'Antigravity AI coding assistant',
    installPath: '.antigravity/skills/',
    skillFilename: 'SKILL.md',
    supportsQuickRef: true,
    frontmatter: '---\nskill: CybrDesign\nversion: 1.0.0\n---',
    configFiles: ['antigravity.json']
  },
  {
    id: 'copilot',
    name: 'GitHub Copilot',
    description: 'GitHub Copilot with custom instructions',
    installPath: '.github/copilot/',
    skillFilename: 'cybrdesign.md',
    supportsQuickRef: false,
    frontmatter: '# CybrDesign Instructions',
    configFiles: ['copilot.json']
  },
  {
    id: 'kiro',
    name: 'Kiro',
    description: 'Kiro AI development environment',
    installPath: '.kiro/skills/',
    skillFilename: 'SKILL.md',
    supportsQuickRef: true,
    frontmatter: '---\nname: CybrDesign\ndescription: AI-powered design system\n---',
    configFiles: ['kiro.json']
  },
  {
    id: 'roocode',
    name: 'Roo Code',
    description: 'Roo Code VS Code extension',
    installPath: '.roo/rules/',
    skillFilename: 'cybrdesign.md',
    supportsQuickRef: true,
    frontmatter: '---\nname: CybrDesign\ndescription: AI-powered design system generator\n---',
    configFiles: ['roocode.json']
  },
  {
    id: 'codex',
    name: 'OpenAI Codex',
    description: 'OpenAI Codex CLI',
    installPath: '.codex/skills/',
    skillFilename: 'SKILL.md',
    supportsQuickRef: true,
    frontmatter: '---\nskill: CybrDesign\ndescription: AI-powered design system\nversion: 1.0.0\n---',
    configFiles: ['codex.json']
  },
  {
    id: 'qoder',
    name: 'Qoder',
    description: 'Qoder AI coding assistant',
    installPath: '.qoder/skills/',
    skillFilename: 'SKILL.md',
    supportsQuickRef: true,
    frontmatter: '---\nname: CybrDesign\ndescription: AI-powered design system\n---',
    configFiles: ['qoder.json']
  },
  {
    id: 'gemini',
    name: 'Gemini CLI',
    description: 'Google Gemini CLI',
    installPath: '.gemini/skills/',
    skillFilename: 'SKILL.md',
    supportsQuickRef: true,
    frontmatter: '---\nname: CybrDesign\ndescription: AI-powered design system\n---',
    configFiles: ['gemini.json']
  },
  {
    id: 'trae',
    name: 'Trae',
    description: 'Trae AI-powered IDE',
    installPath: '.trae/rules/',
    skillFilename: 'cybrdesign.md',
    supportsQuickRef: true,
    frontmatter: '---\nname: CybrDesign\ndescription: AI-powered design system\n---',
    configFiles: ['trae.json']
  },
  {
    id: 'opencode',
    name: 'OpenCode',
    description: 'OpenCode AI assistant',
    installPath: '.opencode/skills/',
    skillFilename: 'SKILL.md',
    supportsQuickRef: true,
    frontmatter: '---\nname: CybrDesign\ndescription: AI-powered design system\n---',
    configFiles: ['opencode.json']
  },
  {
    id: 'continue',
    name: 'Continue',
    description: 'Continue VS Code extension',
    installPath: '.continue/skills/',
    skillFilename: 'SKILL.md',
    supportsQuickRef: true,
    frontmatter: '---\nname: CybrDesign\ndescription: AI-powered design system\n---',
    configFiles: ['continue.json']
  },
  {
    id: 'codebuddy',
    name: 'CodeBuddy',
    description: 'CodeBuddy AI assistant',
    installPath: '.codebuddy/skills/',
    skillFilename: 'SKILL.md',
    supportsQuickRef: true,
    frontmatter: '---\nname: CybrDesign\ndescription: AI-powered design system\n---',
    configFiles: ['codebuddy.json']
  },
  {
    id: 'droid',
    name: 'Droid',
    description: 'Droid AI coding assistant',
    installPath: '.droid/skills/',
    skillFilename: 'SKILL.md',
    supportsQuickRef: true,
    frontmatter: '---\nname: CybrDesign\ndescription: AI-powered design system\n---',
    configFiles: ['droid.json']
  },
  {
    id: 'openclaw',
    name: 'OpenClaw',
    description: 'OpenClaw agent framework',
    installPath: '.openclaw/skills/cybrdesign/',
    skillFilename: 'SKILL.md',
    supportsQuickRef: true,
    frontmatter: '---\nname: cybrdesign\ndescription: AI-powered design system generator for coding assistants\nversion: 1.0.0\n---',
    configFiles: ['openclaw.json']
  }
];

export function getPlatform(id: string): AIPlatform | undefined {
  return platforms.find(p => p.id === id.toLowerCase());
}

export function getAllPlatforms(): AIPlatform[] {
  return platforms;
}

export function detectInstalledPlatforms(): string[] {
  const detected: string[] = [];

  const homeDir = process.env.HOME || process.env.USERPROFILE || '.';

  const indicators: Record<string, string[]> = {
    claude: ['.claude', '.claude.json'],
    cursor: ['.cursor', 'cursor.json'],
    windsurf: ['.windsurf', '.codeium/windsurf'],
    copilot: ['.github/copilot'],
    kiro: ['.kiro'],
    roocode: ['.roo'],
    codex: ['.codex'],
    gemini: ['.gemini', '.google/gemini'],
    trae: ['.trae'],
    opencode: ['.opencode'],
    continue: ['.continue', '.vscode/extensions/continue'],
    codebuddy: ['.codebuddy'],
    droid: ['.droid'],
    openclaw: ['.openclaw']
  };

  for (const [platformId, paths] of Object.entries(indicators)) {
    for (const indicator of paths) {
      const fullPath = path.join(homeDir, indicator);
      try {
        fs.accessSync(fullPath);
        detected.push(platformId);
        break;
      } catch {
        // Path doesn't exist
      }
    }
  }

  return [...new Set(detected)];
}
