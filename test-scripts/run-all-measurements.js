/**
 * Automated Energy Measurement Runner
 * 
 * This script runs all test scenarios for all frameworks in sequence,
 * with proper cooldown periods and prompts for HWiNFO logging.
 * 
 * Usage:
 *   node run-all-measurements.js
 *   node run-all-measurements.js --runs 10
 *   node run-all-measurements.js --framework react
 */

const { spawn } = require('child_process');
const readline = require('readline');
const fs = require('fs');
const path = require('path');

// Configuration
const FRAMEWORKS = [
  { name: 'react', port: 3000 },
  { name: 'vue', port: 8080 },
  { name: 'svelte', port: 5173 },
  { name: 'angular', port: 4200 }
];

const SCENARIOS = [
  { name: 'simple', script: 'scenario-a-simple.js', cooldown: 120 },
  { name: 'medium', script: 'scenario-b-medium.js', cooldown: 180 },
  { name: 'complex', script: 'scenario-c-complex.js', cooldown: 240 }
];

// Parse command line arguments
const args = process.argv.slice(2);
let numRuns = 1;
let selectedFramework = null;

for (let i = 0; i < args.length; i++) {
  if (args[i] === '--runs' && args[i + 1]) {
    numRuns = parseInt(args[i + 1]);
    i++;
  } else if (args[i] === '--framework' && args[i + 1]) {
    selectedFramework = args[i + 1];
    i++;
  } else if (args[i] === '--help') {
    console.log(`
Energy Measurement Automation Script

Usage:
  node run-all-measurements.js [options]

Options:
  --runs <number>          Number of runs per scenario (default: 1)
  --framework <name>       Run only specific framework (react/vue/svelte/angular)
  --help                   Show this help message

Examples:
  node run-all-measurements.js
  node run-all-measurements.js --runs 10
  node run-all-measurements.js --framework react --runs 5
    `);
    process.exit(0);
  }
}

// Filter frameworks if specific one selected
const frameworksToTest = selectedFramework
  ? FRAMEWORKS.filter(f => f.name === selectedFramework)
  : FRAMEWORKS;

if (frameworksToTest.length === 0) {
  console.error(`Error: Framework "${selectedFramework}" not found.`);
  console.error('Available frameworks: react, vue, svelte, angular');
  process.exit(1);
}

// Create readline interface for user prompts
const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout
});

function prompt(question) {
  return new Promise(resolve => {
    rl.question(question, answer => {
      resolve(answer);
    });
  });
}

function sleep(seconds) {
  return new Promise(resolve => setTimeout(resolve, seconds * 1000));
}

function runScript(scriptPath, framework, port) {
  return new Promise((resolve, reject) => {
    console.log(`\n▶️  Running: ${scriptPath} ${framework} ${port}`);
    
    const child = spawn('node', [scriptPath, framework, port], {
      stdio: 'inherit',
      shell: true
    });

    child.on('close', code => {
      if (code === 0) {
        resolve();
      } else {
        reject(new Error(`Script exited with code ${code}`));
      }
    });

    child.on('error', reject);
  });
}

async function runMeasurementSession() {
  console.log('\n╔════════════════════════════════════════════════════════════╗');
  console.log('║     AUTOMATED ENERGY MEASUREMENT RUNNER                    ║');
  console.log('╚════════════════════════════════════════════════════════════╝\n');
  
  console.log(`Configuration:`);
  console.log(`  • Frameworks: ${frameworksToTest.map(f => f.name).join(', ')}`);
  console.log(`  • Scenarios: ${SCENARIOS.map(s => s.name).join(', ')}`);
  console.log(`  • Runs per scenario: ${numRuns}`);
  console.log(`  • Total tests: ${frameworksToTest.length * SCENARIOS.length * numRuns}`);
  console.log('');

  // Pre-flight checks
  console.log('📋 Pre-flight Checklist:\n');
  console.log('  ✓ All 4 frameworks should be running:');
  console.log('    - React:   http://localhost:3000');
  console.log('    - Vue:     http://localhost:8080');
  console.log('    - Svelte:  http://localhost:5173');
  console.log('    - Angular: http://localhost:4200\n');
  console.log('  ✓ HWiNFO should be open and ready');
  console.log('  ✓ Close all unnecessary applications');
  console.log('  ✓ Disable Windows updates');
  console.log('  ✓ Set power plan to "High Performance"\n');

  const ready = await prompt('Are you ready to begin? (yes/no): ');
  if (ready.toLowerCase() !== 'yes' && ready.toLowerCase() !== 'y') {
    console.log('Measurement cancelled.');
    rl.close();
    return;
  }

  // Create log directory
  const logDir = path.join(__dirname, '..', 'measurements', 'hwinfo-logs');
  if (!fs.existsSync(logDir)) {
    fs.mkdirSync(logDir, { recursive: true });
  }

  // Create session log
  const sessionId = new Date().toISOString().replace(/[:.]/g, '-').slice(0, -5);
  const sessionLogPath = path.join(logDir, `session-${sessionId}.log`);
  const sessionLog = [];

  function log(message) {
    const timestamp = new Date().toISOString();
    const logEntry = `[${timestamp}] ${message}`;
    console.log(logEntry);
    sessionLog.push(logEntry);
    fs.appendFileSync(sessionLogPath, logEntry + '\n');
  }

  log('='.repeat(60));
  log('MEASUREMENT SESSION STARTED');
  log('='.repeat(60));

  try {
    for (const framework of frameworksToTest) {
      log(`\n${'='.repeat(60)}`);
      log(`FRAMEWORK: ${framework.name.toUpperCase()} (Port ${framework.port})`);
      log('='.repeat(60));

      for (const scenario of SCENARIOS) {
        log(`\n${'-'.repeat(60)}`);
        log(`SCENARIO: ${scenario.name.toUpperCase()}`);
        log('-'.repeat(60));

        for (let run = 1; run <= numRuns; run++) {
          log(`\n📊 Run ${run}/${numRuns}`);
          
          // Prompt to start HWiNFO logging
          console.log('\n┌─────────────────────────────────────────────────────────┐');
          console.log('│  🔴 START HWINFO LOGGING NOW                            │');
          console.log('├─────────────────────────────────────────────────────────┤');
          console.log('│  1. Right-click in HWiNFO Sensors window                │');
          console.log('│  2. Select: Logging → Start Logging                     │');
          console.log('│  3. Save as: hwinfo-logs/                               │');
          console.log(`│     ${framework.name}-${scenario.name}-run${run}.csv`);
          console.log('│  4. Click "Start"                                       │');
          console.log('└─────────────────────────────────────────────────────────┘\n');
          
          await prompt('Press ENTER when HWiNFO logging has started...');
          
          const runStartTime = new Date();
          log(`HWiNFO logging started at ${runStartTime.toISOString()}`);
          
          // Run the test scenario
          const scriptPath = path.join(__dirname, scenario.script);
          
          try {
            await runScript(scriptPath, framework.name, framework.port);
            log(`✅ Test completed successfully`);
          } catch (error) {
            log(`❌ Test failed: ${error.message}`);
          }
          
          const runEndTime = new Date();
          log(`Test ended at ${runEndTime.toISOString()}`);
          
          // Prompt to stop HWiNFO logging
          console.log('\n┌─────────────────────────────────────────────────────────┐');
          console.log('│  ⏹️  STOP HWINFO LOGGING NOW                            │');
          console.log('├─────────────────────────────────────────────────────────┤');
          console.log('│  1. Right-click in HWiNFO Sensors window                │');
          console.log('│  2. Select: Logging → Stop Logging                      │');
          console.log('│  3. Verify file was saved                               │');
          console.log('└─────────────────────────────────────────────────────────┘\n');
          
          await prompt('Press ENTER when HWiNFO logging has stopped...');
          log(`HWiNFO logging stopped`);
          
          // Cooldown period
          if (run < numRuns || scenario !== SCENARIOS[SCENARIOS.length - 1]) {
            const cooldownTime = scenario.cooldown;
            log(`⏳ Cooldown period: ${cooldownTime} seconds`);
            console.log(`\nCooling down for ${cooldownTime} seconds...`);
            
            for (let i = cooldownTime; i > 0; i -= 10) {
              process.stdout.write(`\r⏳ ${i} seconds remaining...`);
              await sleep(10);
            }
            console.log('\r✅ Cooldown complete!          \n');
            log('Cooldown complete');
          }
        }
      }
    }

    log('\n' + '='.repeat(60));
    log('✅ ALL MEASUREMENTS COMPLETED SUCCESSFULLY!');
    log('='.repeat(60));
    
    console.log('\n╔════════════════════════════════════════════════════════════╗');
    console.log('║  ✅ MEASUREMENT SESSION COMPLETE!                          ║');
    console.log('╚════════════════════════════════════════════════════════════╝\n');
    
    console.log('📁 Your data is saved in:');
    console.log(`   • Performance data: measurements/[framework]/`);
    console.log(`   • HWiNFO logs: measurements/hwinfo-logs/`);
    console.log(`   • Session log: ${sessionLogPath}\n`);
    
    console.log('📊 Next steps:');
    console.log('   1. Review the HWiNFO CSV files');
    console.log('   2. Run analysis: cd analysis && python analyze-hwinfo.py');
    console.log('   3. Generate charts and reports\n');

  } catch (error) {
    log(`\n❌ ERROR: ${error.message}`);
    console.error('\n❌ An error occurred:', error);
  } finally {
    rl.close();
  }
}

// Run the measurement session
runMeasurementSession().catch(error => {
  console.error('Fatal error:', error);
  process.exit(1);
});
