/**
 * Scenario B - Medium (1,000 items)
 * - Load dashboard
 * - Add 100 items × 10 → 1,000 total
 * - Filter + sort → heavy computation
 * - Refresh all 25 widgets
 * - Navigate + form submission
 * Expected: ~60-120 seconds execution (human-like behavior)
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

async function humanType(page, selector, text) {
  await humanClick(page, selector);
  await delay(randomDelay(200, 500));
  
  for (const char of text) {
    await page.type(selector, char, { delay: randomDelay(50, 150) });
  }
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
  console.log(`Starting Scenario B (Medium) for ${FRAMEWORK}...`);
  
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
    scenario: 'medium',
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
    
    // 2. Add 100 items × 10 = 1,000 items
    console.log('2. Adding 1,000 items (10 × 100)...');
    const addStart = Date.now();
    for (let i = 0; i < 10; i++) {
      await humanClick(page, '#add-btn');
      await delay(randomDelay(500, 1000)); // Allow time for re-render
      
      // Human occasionally pauses to observe
      if (i % 3 === 0) {
        await humanWait(page, 1000, 2000);
        await humanScroll(page);
      }
    }
    const addTime = Date.now() - addStart;
    metrics.actions.push({ action: 'add_1000_items', duration: addTime, iterations: 10 });
    
    // Human reviews all the added items
    await humanWait(page, 2000, 3500);
    await humanScroll(page);
    
    // 3. Filter items
    console.log('3. Filtering items...');
    const filterStart = Date.now();
    await humanClick(page, '#filter-btn');
    await delay(randomDelay(1000, 1500));
    const filterTime = Date.now() - filterStart;
    metrics.actions.push({ action: 'filter_items', duration: filterTime });
    
    // Human examines filtered results
    await humanWait(page, 1500, 2500);
    await humanScroll(page);
    
    // 4. Sort items
    console.log('4. Sorting items...');
    const sortStart = Date.now();
    await humanClick(page, '#sort-btn');
    await delay(randomDelay(1000, 1500));
    const sortTime = Date.now() - sortStart;
    metrics.actions.push({ action: 'sort_items', duration: sortTime });
    
    // Human reviews sorted data
    await humanWait(page, 1500, 2500);
    await humanScroll(page);
    
    // 5. Refresh all widgets
    console.log('5. Refreshing widgets...');
    const refreshStart = Date.now();
    await humanClick(page, '#refresh-widgets');
    await delay(randomDelay(1500, 2500)); // Wait for widget updates
    const refreshTime = Date.now() - refreshStart;
    metrics.actions.push({ action: 'refresh_widgets', duration: refreshTime });
    
    // Human observes widget updates
    await humanWait(page, 2000, 3000);
    await humanScroll(page);
    
    // 6. Navigate to Contact
    console.log('6. Navigating to Contact...');
    const nav1Start = Date.now();
    await humanClick(page, 'a[href="/contact"]');
    await waitForUrlChange(page, '/contact');
    const nav1Time = Date.now() - nav1Start;
    metrics.actions.push({ action: 'navigate_to_contact', duration: nav1Time });
    
    // Human reads contact page before filling form
    await humanWait(page, 2000, 3500);
    await humanScroll(page);
    
    // 7. Fill and submit form
    console.log('7. Submitting contact form...');
    const formStart = Date.now();
    
    // Type name with human-like speed
    await humanType(page, 'input[name="name"]', 'Test User');
    await humanWait(page, 500, 1000);
    
    // Type email
    await humanType(page, 'input[name="email"]', 'test@example.com');
    await humanWait(page, 500, 1000);
    
    // Type message
    await humanType(page, 'textarea[name="message"]', 'This is a test message for energy measurement.');
    await humanWait(page, 1000, 2000);
    
    // Human reviews form before submitting
    await humanScroll(page);
    await humanWait(page, 1000, 1500);
    
    await humanClick(page, 'button[type="submit"]');
    await delay(randomDelay(800, 1200));
    const formTime = Date.now() - formStart;
    metrics.actions.push({ action: 'submit_form', duration: formTime });
    
    // Human sees confirmation
    await humanWait(page, 1500, 2500);
    
    // 8. Navigate back to Home
    console.log('8. Navigating back to Home...');
    const nav2Start = Date.now();
    await humanClick(page, 'a[href="/"]');
    await waitForUrlChange(page, '/');
    const nav2Time = Date.now() - nav2Start;
    metrics.actions.push({ action: 'navigate_to_home', duration: nav2Time });
    
    // Final review
    await humanWait(page, 1500, 2500);
    await humanScroll(page);
    
    const totalTime = Date.now() - startTime;
    metrics.totalDuration = totalTime;
    metrics.actions.push({ action: 'total', duration: totalTime });
    
    console.log(`Scenario B completed in ${totalTime}ms (${(totalTime/1000).toFixed(1)}s)`);
    
  } catch (error) {
    console.error('Error during scenario execution:', error);
    metrics.error = error.message;
  } finally {
    await browser.close();
  }
  
  const outputFile = path.join(OUTPUT_DIR, 'medium.json');
  fs.appendFileSync(outputFile, JSON.stringify(metrics) + '\n');
  console.log(`Metrics saved to ${outputFile}`);
}

runScenario().catch(console.error);
