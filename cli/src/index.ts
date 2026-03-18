#!/usr/bin/env node
import { program } from 'commander';
import chalk from 'chalk';
import { initCommand } from './commands/init.js';
import { updateCommand } from './commands/update.js';
import { scanCommand } from './commands/scan.js';
import { exportCommand } from './commands/export.js';
import { previewCommand } from './commands/preview.js';
import { logger } from './utils/logger.js';

const banner = `
${chalk.cyan('╔══════════════════════════════════════════╗')}
${chalk.cyan('║')}  ${chalk.bold.magenta('⚡ CybrDesign')} ${chalk.gray('by')} ${chalk.bold('Cybrflux')}          ${chalk.cyan('║')}
${chalk.cyan('║')}  ${chalk.dim('AI-powered design system generator')}      ${chalk.cyan('║')}
${chalk.cyan('╚══════════════════════════════════════════╝')}
`;

console.log(banner);

program
  .name('cybrdesign')
  .description('AI-powered design system generator for coding assistants')
  .version('1.0.0', '-v, --version', 'Display version number')
  .helpOption('-h, --help', 'Display help for command')
  .configureOutput({
    outputError: (str, write) => write(chalk.red(str))
  });

program
  .command('init')
  .description('Install CybrDesign skill for your AI coding assistant')
  .option('-a, --ai <platform>', 'Target AI platform (claude, cursor, windsurf, etc.)')
  .option('-f, --force', 'Overwrite existing installation', false)
  .action(async (options) => {
    try {
      await initCommand(options);
    } catch (error) {
      logger.error('Init command failed', error);
      process.exit(1);
    }
  });

program
  .command('scan')
  .description('Scan existing project for design tokens and improvement opportunities')
  .option('-d, --dir <path>', 'Project directory to scan', '.')
  .option('-o, --output <format>', 'Output format (table, json, markdown)', 'table')
  .option('--fix', 'Auto-fix issues where possible', false)
  .action(async (options) => {
    try {
      await scanCommand(options);
    } catch (error) {
      logger.error('Scan command failed', error);
      process.exit(1);
    }
  });

program
  .command('export')
  .description('Export design system in various formats')
  .requiredOption('-f, --format <format>', 'Export format (tailwind|css|json)')
  .option('-o, --output <path>', 'Output file path')
  .option('--theme <name>', 'Theme to export', 'default')
  .action(async (options) => {
    try {
      await exportCommand(options);
    } catch (error) {
      logger.error('Export command failed', error);
      process.exit(1);
    }
  });

program
  .command('preview')
  .description('Generate and open HTML preview of your design system')
  .option('-p, --port <number>', 'Port for preview server (optional)')
  .option('-o, --output <path>', 'Output HTML file path', './cybrdesign-preview.html')
  .option('--no-open', 'Do not open browser automatically')
  .action(async (options) => {
    try {
      await previewCommand(options);
    } catch (error) {
      logger.error('Preview command failed', error);
      process.exit(1);
    }
  });

program
  .command('update')
  .description('Update CybrDesign skill to the latest version')
  .option('--check', 'Check for updates without installing', false)
  .action(async (options) => {
    try {
      await updateCommand(options);
    } catch (error) {
      logger.error('Update command failed', error);
      process.exit(1);
    }
  });

// Handle unknown commands
program.on('command:*', (operands) => {
  logger.error(`Unknown command: ${operands[0]}`);
  console.log(chalk.dim('\nRun') + chalk.cyan(' cybrdesign --help') + chalk.dim(' to see available commands.\n'));
  process.exit(1);
});

// Show help if no command provided
if (process.argv.length === 2) {
  program.help();
}

program.parse();
