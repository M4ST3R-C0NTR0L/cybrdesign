import fs from 'fs';
import path from 'path';
import type { ScanOptions, ScanResult, DesignToken, Issue } from '../types/index.js';
import { logger } from '../utils/logger.js';
import chalk from 'chalk';

export async function scanCommand(options: ScanOptions): Promise<void> {
  logger.section('Scanning Project');
  logger.info(`Scanning directory: ${chalk.dim(path.resolve(options.dir))}`);
  
  const spinner = logger.spinner('Analyzing project files...');
  spinner.start();
  
  const results: ScanResult[] = [];
  
  try {
    // Scan for package.json
    const packageResult = await scanPackageJson(options.dir);
    if (packageResult) results.push(packageResult);
    
    // Scan for Tailwind config
    const tailwindResult = await scanTailwindConfig(options.dir);
    if (tailwindResult) results.push(tailwindResult);
    
    // Scan for CSS files
    const cssResults = await scanCssFiles(options.dir);
    results.push(...cssResults);
    
    spinner.succeed(`Found ${results.length} configuration files`);
    
    // Display results
    displayResults(results, options.output);
    
    // Auto-fix if requested
    if (options.fix) {
      await autoFixIssues(results, options.dir);
    }
    
  } catch (error) {
    spinner.fail('Scan failed');
    throw error;
  }
}

async function scanPackageJson(dir: string): Promise<ScanResult | null> {
  const packagePath = path.join(dir, 'package.json');
  
  try {
    const content = fs.readFileSync(packagePath, 'utf-8');
    const pkg = JSON.parse(content);
    const tokens: DesignToken[] = [];
    const issues: Issue[] = [];
    const suggestions: string[] = [];
    
    // Check for styling dependencies
    const deps = { ...pkg.dependencies, ...pkg.devDependencies };
    
    if (deps.tailwindcss) {
      tokens.push({
        name: 'tailwind-version',
        value: deps.tailwindcss,
        type: 'other'
      });
    }
    
    if (deps['styled-components']) {
      suggestions.push('Consider migrating to Tailwind CSS for better design system integration');
    }
    
    if (!deps.tailwindcss && !deps.sass && !deps.less) {
      suggestions.push('Add Tailwind CSS for a utility-first design system');
    }
    
    return {
      file: 'package.json',
      type: 'package',
      tokens,
      issues,
      suggestions
    };
  } catch {
    return null;
  }
}

async function scanTailwindConfig(dir: string): Promise<ScanResult | null> {
  const configPaths = [
    'tailwind.config.js',
    'tailwind.config.ts',
    'tailwind.config.mjs',
    'tailwind.config.cjs'
  ];
  
  for (const configFile of configPaths) {
    const configPath = path.join(dir, configFile);
    
    try {
      const content = fs.readFileSync(configPath, 'utf-8');
      const tokens: DesignToken[] = [];
      const issues: Issue[] = [];
      const suggestions: string[] = [];
      
      // Parse colors
      const colorMatch = content.match(/colors:\s*\{([^}]+)\}/s);
      if (colorMatch) {
        const colorLines = colorMatch[1].split('\n');
        for (const line of colorLines) {
          const match = line.match(/(\w+):\s*['"]([^'"]+)['"]/);
          if (match) {
            tokens.push({
              name: `color-${match[1]}`,
              value: match[2],
              type: 'color'
            });
          }
        }
      }
      
      // Parse spacing
      const spacingMatch = content.match(/spacing:\s*\{([^}]+)\}/s);
      if (spacingMatch) {
        suggestions.push('Custom spacing scale detected - consider using standard 4px base scale');
      }
      
      // Check for dark mode
      if (!content.includes('darkMode')) {
        suggestions.push('Add darkMode configuration for better accessibility');
      }
      
      return {
        file: configFile,
        type: 'tailwind',
        tokens,
        issues,
        suggestions
      };
    } catch {
      continue;
    }
  }
  
  return null;
}

async function scanCssFiles(dir: string): Promise<ScanResult[]> {
  const results: ScanResult[] = [];
  
  const findCssFiles = (currentDir: string): string[] => {
    const files: string[] = [];
    
    try {
      const entries = fs.readdirSync(currentDir, { withFileTypes: true });
      
      for (const entry of entries) {
        const fullPath = path.join(currentDir, entry.name);
        
        if (entry.isDirectory() && !entry.name.startsWith('.') && entry.name !== 'node_modules') {
          files.push(...findCssFiles(fullPath));
        } else if (entry.isFile() && /\.(css|scss|sass|less)$/.test(entry.name)) {
          files.push(fullPath);
        }
      }
    } catch {
      // Ignore permission errors
    }
    
    return files;
  };
  
  const cssFiles = findCssFiles(dir);
  
  for (const file of cssFiles.slice(0, 5)) { // Limit to first 5 CSS files
    try {
      const content = fs.readFileSync(file, 'utf-8');
      const relativePath = path.relative(dir, file);
      const tokens: DesignToken[] = [];
      const issues: Issue[] = [];
      const suggestions: string[] = [];
      
      // Extract CSS variables
      const cssVarRegex = /--([\w-]+):\s*([^;]+);/g;
      let match;
      while ((match = cssVarRegex.exec(content)) !== null) {
        const [, name, value] = match;
        tokens.push({
          name: `--${name}`,
          value: value.trim(),
          type: name.includes('color') ? 'color' : 
                name.includes('space') || name.includes('gap') ? 'spacing' :
                name.includes('font') ? 'typography' : 'other'
        });
      }
      
      // Check for hardcoded values
      if (content.includes('px') && !content.includes('rem') && !content.includes('em')) {
        suggestions.push('Consider using rem units instead of px for better accessibility');
      }
      
      // Check for color contrast (basic)
      const colorMatches = content.match(/#[0-9a-fA-F]{3,8}/g) || [];
      if (colorMatches.length > 0) {
        suggestions.push('Verify color contrast ratios meet WCAG 2.1 AA standards');
      }
      
      if (tokens.length > 0 || issues.length > 0 || suggestions.length > 0) {
        results.push({
          file: relativePath,
          type: 'css',
          tokens,
          issues,
          suggestions
        });
      }
    } catch {
      continue;
    }
  }
  
  return results;
}

function displayResults(results: ScanResult[], format: string): void {
  if (format === 'json') {
    console.log(JSON.stringify(results, null, 2));
    return;
  }
  
  logger.blank();
  
  for (const result of results) {
    logger.section(`${result.type.toUpperCase()}: ${result.file}`);
    
    if (result.tokens.length > 0) {
      console.log(chalk.bold('  Design Tokens:'));
      for (const token of result.tokens) {
        const icon = token.type === 'color' ? '🎨' :
                     token.type === 'spacing' ? '📐' :
                     token.type === 'typography' ? '✍️' : '🎯';
        console.log(`    ${icon} ${chalk.cyan(token.name)}: ${chalk.dim(token.value)}`);
      }
      logger.blank();
    }
    
    if (result.issues.length > 0) {
      console.log(chalk.bold('  Issues:'));
      for (const issue of result.issues) {
        const icon = issue.severity === 'error' ? '🔴' :
                     issue.severity === 'warning' ? '🟡' : '🔵';
        const color = issue.severity === 'error' ? chalk.red :
                      issue.severity === 'warning' ? chalk.yellow : chalk.blue;
        console.log(`    ${icon} ${color(issue.message)}`);
      }
      logger.blank();
    }
    
    if (result.suggestions.length > 0) {
      console.log(chalk.bold('  Suggestions:'));
      for (const suggestion of result.suggestions) {
        console.log(`    💡 ${chalk.green(suggestion)}`);
      }
      logger.blank();
    }
    
    logger.divider();
  }
  
  // Summary
  const totalTokens = results.reduce((sum, r) => sum + r.tokens.length, 0);
  const totalIssues = results.reduce((sum, r) => sum + r.issues.length, 0);
  const totalSuggestions = results.reduce((sum, r) => sum + r.suggestions.length, 0);
  
  logger.section('Summary');
  logger.table({
    'Files scanned': String(results.length),
    'Design tokens': String(totalTokens),
    'Issues found': String(totalIssues),
    'Suggestions': String(totalSuggestions)
  });
}

async function autoFixIssues(results: ScanResult[], _dir: string): Promise<void> {
  const fixableIssues = results.flatMap(r => 
    r.issues.filter(i => i.fixable)
  );
  
  if (fixableIssues.length === 0) {
    logger.info('No auto-fixable issues found');
    return;
  }
  
  logger.info(`Auto-fixing ${fixableIssues.length} issues...`);
  // Implementation for auto-fix would go here
}
