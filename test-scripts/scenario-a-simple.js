/**
 * Scenario A - Simple (100 items)
 * - Load dashboard
 * - Add 100 items → triggers re-render
 * - Filter items → DOM mutations
 * - Navigate between 3 pages
 * Expected: ~30-60 seconds execution (human-like behavior)
 */

const puppeteer = require('puppeteer');
const fs = require('fs');
const path = require('path');

const FRAMEWORK = process.argv[2] || 'react';
const PORT = process.argv[3] || '3000';
const OUTPUT_DIR = path.join(__dirname, '..', 'measurements', FRAMEWORK);

// Ensure output directory exists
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
  // Move mouse to element first (simulates human cursor movement)
  const element = await page.$(selector);
  if (element) {
    const box = await element.boundingBox();
    if (box) {
      // Add slight randomness to click position
      const x = box.x + box.width / 2 + randomDelay(-5, 5);
      const y = box.y + box.height / 2 + randomDelay(-5, 5);
      await page.mouse.move(x, y, { steps: randomDelay(5, 15) });
      await delay(randomDelay(100, 300)); // Brief pause before click
    }
  }
  await page.click(selector);
}

async function humanType(page, selector, text) {
  await humanClick(page, selector);
  await delay(randomDelay(200, 500)); // Pause before typing
  
  // Type with variable speed (humans don't type at constant speed)
  for (const char of text) {
    await page.type(selector, char, { delay: randomDelay(50, 150) });
  }
}

async function humanScroll(page) {
  // Scroll down a bit (humans often scroll to view content)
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
  console.log(`Starting Scenario A (Simple) for ${FRAMEWORK}...`);
  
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
  
  // Enable performance monitoring
  await page.setViewport({ width: 1920, height: 1080 });
  
  // Collect performance metrics
  const metrics = {
    scenario: 'simple',
    framework: FRAMEWORK,
    timestamp: new Date().toISOString(),
    actions: []
  };
  
  try {
    // 1. Load dashboard
    console.log('1. Loading dashboard...');
    const startTime = Date.now();
    await page.goto(`http://localhost:${PORT}`, { waitUntil: 'networkidle2' });
    const loadTime = Date.now() - startTime;
    metrics.actions.push({ action: 'load_dashboard', duration: loadTime });
    
    // Human reads the page content
    await humanWait(page, 2000, 4000);
    await humanScroll(page);
    
    // 2. Add 100 items
    console.log('2. Adding 100 items...');
    const addStart = Date.now();
    await humanClick(page, '#add-btn');
    await delay(randomDelay(800, 1500)); // Wait for render
    const addTime = Date.now() - addStart;
    metrics.actions.push({ action: 'add_100_items', duration: addTime });
    
    // Human observes the changes
    await humanWait(page, 1500, 3000);
    await humanScroll(page);
    
    // 3. Filter items
    console.log('3. Filtering items...');
    const filterStart = Date.now();
    await humanClick(page, '#filter-btn');
    await delay(randomDelay(800, 1500)); // Wait for DOM mutations
    const filterTime = Date.now() - filterStart;
    metrics.actions.push({ action: 'filter_items', duration: filterTime });
    
    // Human reviews filtered results
    await humanWait(page, 1500, 2500);
    await humanScroll(page);
    
    // 4. Navigate to About
    console.log('4. Navigating to About...');
    const nav1Start = Date.now();
    await humanClick(page, 'a[href="/about"]');
    await waitForUrlChange(page, '/about');
    const nav1Time = Date.now() - nav1Start;
    metrics.actions.push({ action: 'navigate_to_about', duration: nav1Time });
    
    // Human reads about page
    await humanWait(page, 2000, 4000);
    await humanScroll(page);
    
    // 5. Navigate to Contact
    console.log('5. Navigating to Contact...');
    const nav2Start = Date.now();
    await humanClick(page, 'a[href="/contact"]');
    await waitForUrlChange(page, '/contact');
    const nav2Time = Date.now() - nav2Start;
    metrics.actions.push({ action: 'navigate_to_contact', duration: nav2Time });
    
    // Human reads contact page
    await humanWait(page, 2000, 3500);
    await humanScroll(page);
    
    // 6. Navigate back to Home
    console.log('6. Navigating back to Home...');
    const nav3Start = Date.now();
    await humanClick(page, 'a[href="/"]');
    await waitForUrlChange(page, '/');
    const nav3Time = Date.now() - nav3Start;
    metrics.actions.push({ action: 'navigate_to_home', duration: nav3Time });
    
    // Final observation
    await humanWait(page, 1500, 2500);
    
    const totalTime = Date.now() - startTime;
    metrics.totalDuration = totalTime;
    metrics.actions.push({ action: 'total', duration: totalTime });
    
    console.log(`Scenario A completed in ${totalTime}ms (${(totalTime/1000).toFixed(1)}s)`);
    
  } catch (error) {
    console.error('Error during scenario execution:', error);
    metrics.error = error.message;
  } finally {
    await browser.close();
  }
  
  // Save metrics
  const outputFile = path.join(OUTPUT_DIR, 'simple.json');
  fs.appendFileSync(outputFile, JSON.stringify(metrics) + '\n');
  console.log(`Metrics saved to ${outputFile}`);
}

runScenario().catch(console.error);
