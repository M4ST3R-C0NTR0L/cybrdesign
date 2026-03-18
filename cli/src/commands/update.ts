import type { UpdateOptions } from '../types/index.js';
import { logger } from '../utils/logger.js';
import { getLatestRelease, getPackageVersion } from '../utils/github.js';
import chalk from 'chalk';
import { execSync } from 'child_process';

export async function updateCommand(options: UpdateOptions): Promise<void> {
  logger.section('Checking for Updates');
  
  const spinner = logger.spinner('Checking latest version...');
  spinner.start();
  
  try {
    const [currentVersion, latestRelease] = await Promise.all([
      getPackageVersion(),
      getLatestRelease()
    ]);
    
    spinner.stop();
    
    if (!latestRelease) {
      logger.warn('Could not fetch latest version information');
      return;
    }
    
    const latestVersion = latestRelease.version.replace(/^v/, '');
    const current = currentVersion.replace(/^v/, '');
    
    logger.table({
      'Current version': current,
      'Latest version': latestVersion
    });
    
    if (current === latestVersion) {
      logger.success('You\'re on the latest version!');
      return;
    }
    
    if (options.check) {
      logger.info(`Update available: ${chalk.cyan(current)} → ${chalk.green(latestVersion)}`);
      logger.info(`Release notes: ${chalk.underline(latestRelease.url)}`);
      return;
    }
    
    // Perform update
    logger.blank();
    logger.info(`Updating to v${latestVersion}...`);
    
    const updateSpinner = logger.spinner('Installing latest version...');
    updateSpinner.start();
    
    try {
      execSync('npm install -g cybrdesign@latest', {
        stdio: 'pipe',
        timeout: 120000
      });
      
      updateSpinner.succeed('Update complete!');
      logger.success(`CybrDesign updated to v${latestVersion}`);
      logger.info('Run ' + chalk.cyan('cybrdesign --version') + ' to verify');
      
    } catch (error) {
      updateSpinner.fail('Update failed');
      logger.error('Could not update automatically. Try running:');
      logger.code('npm install -g cybrdesign@latest');
      throw error;
    }
    
  } catch (error) {
    spinner.fail('Check failed');
    throw error;
  }
}
