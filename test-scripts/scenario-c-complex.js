/**
 * Scenario C - Complex (5,000 items)
 * - Load dashboard
 * - Add 100 items × 50 → 5,000 total
 * - Filter + sort + multiple widget updates
 * - Rapid navigation (3 pages × 2)
 * Expected: ~120-180 seconds execution (human-like behavior)
 */

const puppeteer = require('puppeteer');
const fs = require('fs');
const path = require('path');

const FRAMEWORK = process.argv[2] || 'react';
const PORT = process.argv[3] || '3000';
const OUTPUT_DIR = path.join(__dirname, '..', 'measurements', FRAMEWORK);

if (!fs.existsSync(OUTPUT_DIR)) {
  fs.mkdirSync(OUTPUT_DIR, { recursive: true });
}

// Human-like delay helpers
function randomDelay(min, max) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

// Custom delay function (waitForTimeout was removed in Puppeteer v24)
function delay(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}

async function humanWait(page, minMs = 1000, maxMs = 3000) {
  const delayMs = randomDelay(minMs, maxMs);
  await delay(delayMs);
}

async function humanClick(page, selector) {
  const element = await page.$(selector);
  if (element) {
    const box = await element.boundingBox();
    if (box) {
      const x = box.x + box.width / 2 + randomDelay(-5, 5);
      const y = box.y + box.height / 2 + randomDelay(-5, 5);
      await page.mouse.move(x, y, { steps: randomDelay(5, 15) });
      await delay(randomDelay(100, 300));
    }
  }
  await page.click(selector);
}

async function humanScroll(page) {
  await page.evaluate(() => {
    window.scrollBy(0, Math.random() * 300 + 100);
  });
  await delay(randomDelay(300, 800));
}

// Helper for React Router navigation (client-side, no page reload)
async function waitForUrlChange(page, expectedPath, timeout = 5000) {
  await page.waitForFunction(
    (path) => window.location.pathname === path,
    { timeout },
    expectedPath
  );
  // Give React time to render the new page
  await delay(randomDelay(300, 600));
}

async function runScenario() {
  console.log(`Starting Scenario C (Complex) for ${FRAMEWORK}...`);
  
  // Try to find Chrome on Windows
  const chromePaths = [
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Users\\Admin\\AppData\\Local\\Google\\Chrome\\Application\\chrome.exe'
  ];
  let executablePath = null;
  for (const chromePath of chromePaths) {
    if (fs.existsSync(chromePath)) {
      executablePath = chromePath;
      break;
    }
  }
  
  const browser = await puppeteer.launch({
    headless: false,
    executablePath: executablePath,
    args: ['--disable-web-security', '--disable-features=IsolateOrigins,site-per-process']
  });
  
  const page = await browser.newPage();
  await page.setViewport({ width: 1920, height: 1080 });
  
  const metrics = {
    scenario: 'complex',
    framework: FRAMEWORK,
    timestamp: new Date().toISOString(),
    actions: []
  };
  
  try {
    // 1. Load dashboard
    console.log('1. Loading dashboard...');
    const startTime = Date.now();
    await page.goto(`http://localhost:${PORT}`, { waitUntil: 'networkidle2' });
    metrics.actions.push({ action: 'load_dashboard', duration: Date.now() - startTime });
    
    // Human reads the dashboard
    await humanWait(page, 2000, 4000);
    await humanScroll(page);
    
    // 2. Add 100 items × 50 = 5,000 items
    console.log('2. Adding 5,000 items (50 × 100)...');
    const addStart = Date.now();
    for (let i = 0; i < 50; i++) {
      await humanClick(page, '#add-btn');
      
      if (i % 10 === 0) {
        // Periodic pause for stability and human observation
        await delay(randomDelay(300, 600));
        await humanScroll(page);
        await humanWait(page, 1000, 2000);
      } else if (i % 5 === 0) {
        // Occasional brief pause
        await delay(randomDelay(200, 400));
      } else {
        await delay(randomDelay(100, 200));
      }
    }
    const addTime = Date.now() - addStart;
    metrics.actions.push({ action: 'add_5000_items', duration: addTime, iterations: 50 });
    
    // Human reviews all the added items
    await humanWait(page, 2500, 4000);
    await humanScroll(page);
    
    // 3. Filter items
    console.log('3. Filtering items...');
    const filterStart = Date.now();
    await humanClick(page, '#filter-btn');
    await delay(randomDelay(1500, 2500)); // Heavy computation
    const filterTime = Date.now() - filterStart;
    metrics.actions.push({ action: 'filter_items', duration: filterTime });
    
    // Human examines filtered results
    await humanWait(page, 2000, 3000);
    await humanScroll(page);
    
    // 4. Sort items
    console.log('4. Sorting items...');
    const sortStart = Date.now();
    await humanClick(page, '#sort-btn');
    await delay(randomDelay(1500, 2500)); // Heavy computation
    const sortTime = Date.now() - sortStart;
    metrics.actions.push({ action: 'sort_items', duration: sortTime });
    
    // Human reviews sorted data
    await humanWait(page, 2000, 3000);
    await humanScroll(page);
    
    // 5. Refresh widgets multiple times
    console.log('5. Refreshing widgets (3x)...');
    const refreshStart = Date.now();
    for (let i = 0; i < 3; i++) {
      await humanClick(page, '#refresh-widgets');
      await delay(randomDelay(800, 1200));
      
      // Human observes each refresh
      await humanWait(page, 1000, 1500);
      await humanScroll(page);
    }
    const refreshTime = Date.now() - refreshStart;
    metrics.actions.push({ action: 'refresh_widgets_multiple', duration: refreshTime, iterations: 3 });
    
    // Final widget review
    await humanWait(page, 1500, 2500);
    
    // 6. Navigation sequence (less "rapid", more human-paced)
    console.log('6. Navigation sequence (5 page transitions)...');
    const navStart = Date.now();
    
    await humanClick(page, 'a[href="/about"]');
    await waitForUrlChange(page, '/about');
    await humanWait(page, 1500, 2500);
    await humanScroll(page);
    
    await humanClick(page, 'a[href="/contact"]');
    await waitForUrlChange(page, '/contact');
    await humanWait(page, 1500, 2500);
    await humanScroll(page);
    
    await humanClick(page, 'a[href="/about"]');
    await waitForUrlChange(page, '/about');
    await humanWait(page, 1500, 2500);
    await humanScroll(page);
    
    await humanClick(page, 'a[href="/"]');
    await waitForUrlChange(page, '/');
    await humanWait(page, 1500, 2500);
    await humanScroll(page);
    
    await humanClick(page, 'a[href="/contact"]');
    await waitForUrlChange(page, '/contact');
    await humanWait(page, 1500, 2500);
    
    const navTime = Date.now() - navStart;
    metrics.actions.push({ action: 'navigation_sequence', duration: navTime, transitions: 5 });
    
    const totalTime = Date.now() - startTime;
    metrics.totalDuration = totalTime;
    metrics.actions.push({ action: 'total', duration: totalTime });
    
    console.log(`Scenario C completed in ${totalTime}ms (${(totalTime/1000).toFixed(1)}s)`);
    
  } catch (error) {
    console.error('Error during scenario execution:', error);
    metrics.error = error.message;
  } finally {
    await browser.close();
  }
  
  const outputFile = path.join(OUTPUT_DIR, 'complex.json');
  fs.appendFileSync(outputFile, JSON.stringify(metrics) + '\n');
  console.log(`Metrics saved to ${outputFile}`);
}

runScenario().catch(console.error);
