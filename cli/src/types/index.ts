export interface AIPlatform {
  id: string;
  name: string;
  description: string;
  installPath: string;
  skillFilename: string;
  supportsQuickRef: boolean;
  frontmatter: string;
  configFiles?: string[];
}

export interface DesignToken {
  name: string;
  value: string;
  type: 'color' | 'spacing' | 'typography' | 'border' | 'shadow' | 'other';
  category?: string;
}

export interface ScanResult {
  file: string;
  type: 'tailwind' | 'css' | 'package' | 'config';
  tokens: DesignToken[];
  issues: Issue[];
  suggestions: string[];
}

export interface Issue {
  severity: 'error' | 'warning' | 'info';
  message: string;
  line?: number;
  column?: number;
  fixable: boolean;
}

export interface ExportOptions {
  format: 'tailwind' | 'css' | 'json';
  output?: string;
  theme?: string;
}

export interface ScanOptions {
  dir: string;
  output: 'table' | 'json' | 'markdown';
  fix: boolean;
}

export interface InitOptions {
  ai?: string;
  force: boolean;
}

export interface UpdateOptions {
  check: boolean;
}

export interface PreviewOptions {
  port?: string;
  output: string;
  open: boolean;
}

export interface ColorPalette {
  name: string;
  shades: Record<string, string>;
}

export interface TypographyScale {
  name: string;
  size: string;
  lineHeight: string;
  weight: string;
  fontFamily?: string;
}

export interface DesignSystem {
  name: string;
  version: string;
  colors: ColorPalette[];
  typography: TypographyScale[];
  spacing: Record<string, string>;
  borders: Record<string, string>;
  shadows: Record<string, string>;
  animations: Record<string, string>;
}
