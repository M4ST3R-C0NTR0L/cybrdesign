import fs from 'fs';
import path from 'path';
import prompts from 'prompts';
import chalk from 'chalk';
import type { InitOptions, AIPlatform } from '../types/index.js';
import { logger } from '../utils/logger.js';
import { platforms, getPlatform, detectInstalledPlatforms } from '../utils/detect.js';
import { generateSkillFile, getPlatformConfig, copyTemplateFiles } from '../utils/template.js';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

export async function initCommand(options: InitOptions): Promise<void> {
  logger.section('Installing CybrDesign');
  
  let targetPlatform: AIPlatform | undefined;
  
  // Determine target platform
  if (options.ai) {
    targetPlatform = getPlatform(options.ai);
    if (!targetPlatform) {
      logger.error(`Unknown platform: ${options.ai}`);
      logger.info(`Supported platforms: ${platforms.map(p => p.id).join(', ')}`);
      process.exit(1);
    }
  } else {
    // Auto-detect or interactive selection
    const detected = detectInstalledPlatforms();
    
    if (detected.length === 1) {
      const detectedPlatform = getPlatform(detected[0])!;
      logger.info(`Detected ${logger.platform(detectedPlatform.name)} installation`);
      
      const { confirm } = await prompts({
        type: 'confirm',
        name: 'confirm',
        message: `Install CybrDesign for ${detectedPlatform.name}?`,
        initial: true
      });
      
      if (confirm) {
        targetPlatform = detectedPlatform;
      }
    } else if (detected.length > 1) {
      logger.info(`Multiple AI platforms detected: ${detected.map(d => logger.platform(d)).join(', ')}`);
      
      const { platform } = await prompts({
        type: 'select',
        name: 'platform',
        message: 'Which platform would you like to install for?',
        choices: detected.map(id => {
          const p = getPlatform(id)!;
          return { title: p.name, value: id, description: p.description };
        })
      });
      
      if (platform) {
        targetPlatform = getPlatform(platform);
      }
    }
    
    // If still no platform, show full list
    if (!targetPlatform) {
      const { platform } = await prompts({
        type: 'select',
        name: 'platform',
        message: 'Select your AI coding assistant:',
        choices: platforms.map(p => ({
          title: p.name,
          value: p.id,
          description: p.description
        }))
      });
      
      if (!platform) {
        logger.warn('Installation cancelled');
        return;
      }
      
      targetPlatform = getPlatform(platform);
    }
  }
  
  if (!targetPlatform) {
    logger.error('No platform selected');
    process.exit(1);
  }
  
  logger.info(`Installing for ${logger.platform(targetPlatform.name)}...`);
  
  // Create installation directory
  const homeDir = process.env.HOME || process.env.USERPROFILE || '.';
  const installDir = path.join(homeDir, targetPlatform.installPath);
  
  if (fs.existsSync(installDir)) {
    if (!options.force) {
      const { overwrite } = await prompts({
        type: 'confirm',
        name: 'overwrite',
        message: `CybrDesign is already installed. Overwrite?`,
        initial: false
      });
      
      if (!overwrite) {
        logger.info('Installation cancelled');
        return;
      }
    }
    
    // Backup existing installation
    const backupDir = `${installDir}.backup.${Date.now()}`;
    fs.renameSync(installDir, backupDir);
    logger.info(`Backed up existing installation to ${chalk.dim(backupDir)}`);
  }
  
  fs.mkdirSync(installDir, { recursive: true });
  
  const spinner = logger.spinner('Installing CybrDesign skill...');
  spinner.start();
  
  try {
    // Generate and write SKILL.md
    const skillContent = generateSkillFile(targetPlatform, '1.0.0');
    const skillPath = path.join(installDir, targetPlatform.skillFilename);
    fs.writeFileSync(skillPath, skillContent);
    
    // Copy platform config
    const platformConfig = getPlatformConfig(targetPlatform);
    const configPath = path.join(installDir, 'platform.json');
    fs.writeFileSync(configPath, JSON.stringify(platformConfig, null, 2));
    
    // Copy data files
    const dataSourceDir = path.join(__dirname, '../../data');
    const dataTargetDir = path.join(installDir, 'data');
    if (fs.existsSync(dataSourceDir)) {
      copyTemplateFiles(dataSourceDir, dataTargetDir, { platform: targetPlatform.id });
    }
    
    // Copy scripts
    const scriptsSourceDir = path.join(__dirname, '../../scripts');
    const scriptsTargetDir = path.join(installDir, 'scripts');
    if (fs.existsSync(scriptsSourceDir)) {
      copyTemplateFiles(scriptsSourceDir, scriptsTargetDir, { platform: targetPlatform.id });
    }
    
    spinner.succeed(`CybrDesign installed for ${targetPlatform.name}`);
    
    logger.blank();
    logger.success('Installation complete!');
    logger.table({
      'Platform': targetPlatform.name,
      'Location': installDir,
      'Skill File': targetPlatform.skillFilename
    });
    
    // Platform-specific next steps
    logger.blank();
    logger.section('Next Steps');
    
    switch (targetPlatform.id) {
      case 'claude':
        logger.step(1, 'Restart Claude Code');
        logger.step(2, 'Ask: "Use CybrDesign to create a color palette"');
        break;
      case 'cursor':
        logger.step(1, 'Open Cursor Settings');
        logger.step(2, 'Go to Cursor Settings > Rules');
        logger.step(3, 'Enable CybrDesign rule');
        break;
      case 'windsurf':
        logger.step(1, 'Reload Windsurf');
        logger.step(2, 'Ask AI: "Generate a design system"');
        break;
      default:
        logger.step(1, 'Restart your AI assistant');
        logger.step(2, 'Start using CybrDesign commands');
    }
    
  } catch (error) {
    spinner.fail('Installation failed');
    throw error;
  }
}
