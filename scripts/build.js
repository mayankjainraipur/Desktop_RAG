#!/usr/bin/env node
/**
 * Cross-platform build script for LocalRAG Desktop
 * This script detects the platform and runs the appropriate build commands
 */

import { execSync } from 'child_process';
import os from 'os';
import fs from 'fs';
import path from 'path';

// ANSI color codes for terminal output
const colors = {
  reset: '\x1b[0m',
  green: '\x1b[32m',
  red: '\x1b[31m',
  yellow: '\x1b[33m',
  cyan: '\x1b[36m',
};

function log(message, color = colors.reset) {
  console.log(`${color}${message}${colors.reset}`);
}

function checkCommand(command) {
  try {
    execSync(`${command} --version`, { stdio: 'ignore' });
    return true;
  } catch {
    return false;
  }
}

function checkPrerequisites() {
  log('Checking prerequisites...', colors.cyan);
  
  const checks = [
    { name: 'Node.js', command: 'node', required: true },
    { name: 'npm', command: 'npm', required: true },
    { name: 'Rust/Cargo', command: 'cargo', required: true },
  ];

  let allPassed = true;

  for (const check of checks) {
    const passed = checkCommand(check.command);
    if (passed) {
      log(`✓ ${check.name} is installed`, colors.green);
    } else {
      log(`✗ ${check.name} is not installed`, colors.red);
      if (check.required) {
        allPassed = false;
      }
    }
  }

  if (!allPassed) {
    log('\nPlease install missing prerequisites before building.', colors.red);
    log('See BUILD.md for installation instructions.', colors.yellow);
    process.exit(1);
  }

  log('All prerequisites satisfied!', colors.green);
}

function detectPlatform() {
  const platform = os.platform();
  const arch = os.arch();
  
  log(`\nDetected platform: ${platform} (${arch})`, colors.cyan);
  
  return platform;
}

function installDependencies() {
  log('\nInstalling dependencies...', colors.cyan);
  try {
    execSync('npm install', { stdio: 'inherit' });
    log('Dependencies installed successfully!', colors.green);
  } catch (error) {
    log('Failed to install dependencies', colors.red);
    process.exit(1);
  }
}

function clean() {
  log('\nCleaning previous builds...', colors.cyan);
  try {
    // Clean dist directory
    if (fs.existsSync('dist')) {
      fs.rmSync('dist', { recursive: true, force: true });
    }
    
    // Clean Tauri target directory (if exists)
    const targetPath = path.join('src-tauri', 'target');
    if (fs.existsSync(targetPath)) {
      log('Cleaning Tauri build artifacts (this may take a moment)...', colors.yellow);
      fs.rmSync(targetPath, { recursive: true, force: true });
    }
    
    log('Clean completed!', colors.green);
  } catch (error) {
    log(`Warning: Failed to clean some directories: ${error.message}`, colors.yellow);
  }
}

function build(platform, target = null) {
  log(`\nBuilding LocalRAG Desktop for ${platform}...`, colors.cyan);
  
  let buildCommand = 'npm run tauri:build';
  
  if (target) {
    switch (target.toLowerCase()) {
      case 'win':
      case 'windows':
        buildCommand = 'npm run tauri:build:win';
        break;
      case 'mac':
      case 'macos':
        buildCommand = 'npm run tauri:build:mac';
        break;
      case 'linux':
        buildCommand = 'npm run tauri:build:linux';
        break;
      default:
        log(`Unknown target: ${target}`, colors.red);
        process.exit(1);
    }
  }
  
  try {
    log(`Running: ${buildCommand}`, colors.cyan);
    execSync(buildCommand, { stdio: 'inherit' });
    log('\n✓ Build completed successfully!', colors.green);
    
    // Show output location
    showOutputLocation(platform);
  } catch (error) {
    log('\n✗ Build failed!', colors.red);
    process.exit(1);
  }
}

function showOutputLocation(platform) {
  const basePath = path.join('src-tauri', 'target', 'release', 'bundle');
  
  log('\nBuild artifacts location:', colors.cyan);
  
  switch (platform) {
    case 'win32':
      log(`  MSI: ${path.join(basePath, 'msi')}`, colors.green);
      break;
    case 'darwin':
      log(`  DMG: ${path.join(basePath, 'dmg')}`, colors.green);
      break;
    case 'linux':
      log(`  DEB: ${path.join(basePath, 'deb')}`, colors.green);
      log(`  AppImage: ${path.join(basePath, 'appimage')}`, colors.green);
      break;
  }
}

function printUsage() {
  console.log(`
Usage: node scripts/build.js [options]

Options:
  --platform <win|mac|linux>   Build for specific platform
  --clean                       Clean before building
  --check-only                  Only check prerequisites
  --help                        Show this help message

Examples:
  node scripts/build.js                    Build for current platform
  node scripts/build.js --clean            Clean and build
  node scripts/build.js --platform win     Build for Windows
  node scripts/build.js --check-only       Check prerequisites only
  `);
}

// Main execution
function main() {
  const args = process.argv.slice(2);
  
  // Parse arguments
  const options = {
    clean: args.includes('--clean'),
    checkOnly: args.includes('--check-only'),
    help: args.includes('--help'),
    platform: null,
  };
  
  const platformIndex = args.indexOf('--platform');
  if (platformIndex !== -1 && args[platformIndex + 1]) {
    options.platform = args[platformIndex + 1];
  }
  
  if (options.help) {
    printUsage();
    return;
  }
  
  log('='.repeat(60), colors.cyan);
  log('LocalRAG Desktop - Cross-Platform Build Script', colors.cyan);
  log('='.repeat(60), colors.cyan);
  
  // Check prerequisites
  checkPrerequisites();
  
  if (options.checkOnly) {
    log('\nPrerequisite check completed. Exiting.', colors.green);
    return;
  }
  
  const platform = detectPlatform();
  
  // Install dependencies
  installDependencies();
  
  // Clean if requested
  if (options.clean) {
    clean();
  }
  
  // Build
  build(platform, options.platform);
  
  log('\n' + '='.repeat(60), colors.cyan);
  log('Build process completed!', colors.green);
  log('='.repeat(60), colors.cyan);
}

// Run main function
try {
  main();
} catch (error) {
  log(`\nUnexpected error: ${error.message}`, colors.red);
  process.exit(1);
}
