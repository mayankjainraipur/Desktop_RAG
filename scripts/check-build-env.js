#!/usr/bin/env node
/**
 * Build Environment Checker for LocalRAG Desktop
 * Validates that all prerequisites are installed for cross-platform builds
 */

import { execSync } from 'child_process';
import os from 'os';
import fs from 'fs';
import path from 'path';

const colors = {
  reset: '\x1b[0m',
  green: '\x1b[32m',
  red: '\x1b[31m',
  yellow: '\x1b[33m',
  cyan: '\x1b[36m',
  bold: '\x1b[1m',
};

function log(message, color = colors.reset) {
  console.log(`${color}${message}${colors.reset}`);
}

function getVersion(command) {
  try {
    const output = execSync(`${command}`, { encoding: 'utf-8', stdio: 'pipe' });
    return output.trim();
  } catch {
    return null;
  }
}

function checkNodeVersion() {
  const version = process.version;
  const major = parseInt(version.slice(1).split('.')[0]);
  
  if (major >= 18) {
    return { success: true, version, message: `Node.js ${version} (✓ >= 18.0.0)` };
  } else {
    return { 
      success: false, 
      version, 
      message: `Node.js ${version} (✗ requires >= 18.0.0)` 
    };
  }
}

function checkRustVersion() {
  const version = getVersion('rustc --version');
  if (version) {
    return { success: true, version, message: `Rust ${version}` };
  } else {
    return { 
      success: false, 
      version: null, 
      message: 'Rust not found. Install from https://rustup.rs/' 
    };
  }
}

function checkCargoVersion() {
  const version = getVersion('cargo --version');
  if (version) {
    return { success: true, version, message: `Cargo ${version}` };
  } else {
    return { 
      success: false, 
      version: null, 
      message: 'Cargo not found (comes with Rust)' 
    };
  }
}

function checkNpmVersion() {
  const version = getVersion('npm --version');
  if (version) {
    return { success: true, version, message: `npm ${version}` };
  } else {
    return { 
      success: false, 
      version: null, 
      message: 'npm not found (comes with Node.js)' 
    };
  }
}

function checkPlatformSpecific() {
  const platform = os.platform();
  const results = [];

  switch (platform) {
    case 'win32':
      // Check for Visual Studio Build Tools
      const vsWhere = getVersion('where cl.exe 2>nul');
      if (vsWhere) {
        results.push({ 
          success: true, 
          message: 'Visual Studio Build Tools detected' 
        });
      } else {
        results.push({ 
          success: false, 
          message: 'Visual Studio Build Tools not found (required for Windows builds)' 
        });
      }
      break;

    case 'darwin':
      // Check for Xcode Command Line Tools
      const xcode = getVersion('xcode-select -p');
      if (xcode) {
        results.push({ 
          success: true, 
          message: 'Xcode Command Line Tools detected' 
        });
      } else {
        results.push({ 
          success: false, 
          message: 'Xcode Command Line Tools not found. Run: xcode-select --install' 
        });
      }
      break;

    case 'linux':
      // Check for essential Linux build dependencies
      const checks = [
        { cmd: 'pkg-config --version', name: 'pkg-config' },
        { cmd: 'gcc --version', name: 'gcc' },
      ];

      for (const check of checks) {
        const result = getVersion(check.cmd);
        if (result) {
          results.push({ success: true, message: `${check.name} detected` });
        } else {
          results.push({ 
            success: false, 
            message: `${check.name} not found (install build-essential)` 
          });
        }
      }
      break;
  }

  return results;
}

function checkProjectFiles() {
  const requiredFiles = [
    'package.json',
    'src-tauri/tauri.conf.json',
    'src-tauri/Cargo.toml',
    'src-tauri/src/main.rs',
  ];

  const results = [];

  for (const file of requiredFiles) {
    if (fs.existsSync(file)) {
      results.push({ success: true, message: `✓ ${file}` });
    } else {
      results.push({ success: false, message: `✗ ${file} not found` });
    }
  }

  return results;
}

function checkDiskSpace() {
  // Get free disk space
  try {
    let freeSpace = 0;
    const platform = os.platform();

    if (platform === 'win32') {
      const output = execSync('wmic logicaldisk get freespace', { 
        encoding: 'utf-8', 
        stdio: 'pipe' 
      });
      const lines = output.split('\n').filter(line => line.trim());
      if (lines.length > 1) {
        freeSpace = parseInt(lines[1].trim()) / (1024 * 1024 * 1024); // Convert to GB
      }
    } else {
      const output = execSync('df -k .', { encoding: 'utf-8', stdio: 'pipe' });
      const lines = output.split('\n');
      if (lines.length > 1) {
        const parts = lines[1].split(/\s+/);
        freeSpace = parseInt(parts[3]) / (1024 * 1024); // Convert to GB
      }
    }

    const minRequired = 5; // 5 GB minimum recommended
    if (freeSpace >= minRequired) {
      return { 
        success: true, 
        message: `Disk space: ${freeSpace.toFixed(2)} GB available (✓ >= ${minRequired} GB)` 
      };
    } else {
      return { 
        success: false, 
        message: `Disk space: ${freeSpace.toFixed(2)} GB available (✗ recommend >= ${minRequired} GB)` 
      };
    }
  } catch {
    return { success: true, message: 'Disk space: Unable to check' };
  }
}

function main() {
  log('\n' + '='.repeat(70), colors.cyan);
  log(`${colors.bold}LocalRAG Desktop - Build Environment Check${colors.reset}`, colors.cyan);
  log('='.repeat(70) + '\n', colors.cyan);

  const platform = os.platform();
  const arch = os.arch();
  
  log(`Platform: ${platform} (${arch})`, colors.cyan);
  log(`Node Version: ${process.version}`, colors.cyan);
  log(`OS: ${os.type()} ${os.release()}\n`, colors.cyan);

  let allChecksPassed = true;

  // Core requirements
  log(`${colors.bold}Core Requirements:${colors.reset}`, colors.cyan);
  const checks = [
    { name: 'Node.js', fn: checkNodeVersion },
    { name: 'npm', fn: checkNpmVersion },
    { name: 'Rust', fn: checkRustVersion },
    { name: 'Cargo', fn: checkCargoVersion },
  ];

  for (const check of checks) {
    const result = check.fn();
    const icon = result.success ? '✓' : '✗';
    const color = result.success ? colors.green : colors.red;
    log(`${icon} ${result.message}`, color);
    if (!result.success) allChecksPassed = false;
  }

  // Platform-specific requirements
  log(`\n${colors.bold}Platform-Specific Requirements:${colors.reset}`, colors.cyan);
  const platformChecks = checkPlatformSpecific();
  for (const check of platformChecks) {
    const icon = check.success ? '✓' : '✗';
    const color = check.success ? colors.green : colors.red;
    log(`${icon} ${check.message}`, color);
    if (!check.success) allChecksPassed = false;
  }

  // Project files
  log(`\n${colors.bold}Project Files:${colors.reset}`, colors.cyan);
  const fileChecks = checkProjectFiles();
  for (const check of fileChecks) {
    const color = check.success ? colors.green : colors.red;
    log(check.message, color);
    if (!check.success) allChecksPassed = false;
  }

  // System resources
  log(`\n${colors.bold}System Resources:${colors.reset}`, colors.cyan);
  const diskCheck = checkDiskSpace();
  const icon = diskCheck.success ? '✓' : '✗';
  const color = diskCheck.success ? colors.green : colors.yellow;
  log(`${icon} ${diskCheck.message}`, color);

  // Summary
  log('\n' + '='.repeat(70), colors.cyan);
  if (allChecksPassed) {
    log('✓ All checks passed! Your environment is ready for building.', colors.green);
    log('\nYou can now run:', colors.cyan);
    log('  npm run tauri:build        (build for current platform)', colors.cyan);
    log('  npm run build:cross-platform (use the build script)', colors.cyan);
  } else {
    log('✗ Some checks failed. Please resolve the issues above.', colors.red);
    log('\nSee BUILD.md for detailed installation instructions.', colors.yellow);
    process.exit(1);
  }
  log('='.repeat(70) + '\n', colors.cyan);
}

main();
