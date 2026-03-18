import chalk from 'chalk';
import ora, { Ora } from 'ora';

class Logger {
  private verbose = false;

  setVerbose(value: boolean): void {
    this.verbose = value;
  }

  info(message: string): void {
    console.log(chalk.blue('ℹ'), message);
  }

  success(message: string): void {
    console.log(chalk.green('✔'), message);
  }

  warn(message: string): void {
    console.log(chalk.yellow('⚠'), message);
  }

  error(message: string, error?: unknown): void {
    console.error(chalk.red('✖'), message);
    if (error && this.verbose) {
      if (error instanceof Error) {
        console.error(chalk.dim(error.stack || error.message));
      } else {
        console.error(chalk.dim(String(error)));
      }
    }
  }

  spinner(text: string): Ora {
    return ora({
      text: chalk.cyan(text),
      spinner: 'dots',
      color: 'cyan'
    });
  }

  section(title: string): void {
    console.log();
    console.log(chalk.bold.cyan(title));
    console.log(chalk.dim('─'.repeat(title.length)));
  }

  divider(): void {
    console.log(chalk.dim('─'.repeat(50)));
  }

  blank(): void {
    console.log();
  }

  table(data: Record<string, string>): void {
    const maxKeyLength = Math.max(...Object.keys(data).map(k => k.length));
    for (const [key, value] of Object.entries(data)) {
      console.log(`  ${chalk.gray(key.padEnd(maxKeyLength))}  ${value}`);
    }
  }

  list(items: string[], bullet = '  •'): void {
    for (const item of items) {
      console.log(`${chalk.cyan(bullet)} ${item}`);
    }
  }

  step(number: number, message: string): void {
    console.log(chalk.bold.cyan(`  ${number}.`), message);
  }

  highlight(text: string): string {
    return chalk.yellow(text);
  }

  dim(text: string): string {
    return chalk.dim(text);
  }

  bold(text: string): string {
    return chalk.bold(text);
  }

  url(text: string): string {
    return chalk.underline.cyan(text);
  }

  code(text: string): string {
    return chalk.bgBlack.white(` ${text} `);
  }

  platform(name: string): string {
    const colors: Record<string, string> = {
      claude: '#CC785C',
      cursor: '#3ECF8E',
      windsurf: '#4ECDC4',
      copilot: '#6E40C9',
      kiro: '#FF6B6B',
      roocode: '#FFD93D',
      codex: '#6B7280',
      gemini: '#4285F4',
      trae: '#F59E0B',
      opencode: '#10B981',
      continue: '#6366F1',
      codebuddy: '#EC4899',
      droid: '#8B5CF6',
      antigravity: '#14B8A6',
      qoder: '#F97316',
      openclaw: '#00D4AA'
    };
    return chalk.hex(colors[name] || '#FFFFFF')(name);
  }
}

export const logger = new Logger();
