# Human-Like Behavior Enhancements

## Overview
The test scripts have been updated to simulate realistic human behavior instead of executing actions as fast as possible. This provides more accurate energy consumption measurements that reflect real-world usage patterns.

## Key Changes

### 1. **Random Delays Between Actions**
- **Before**: Fixed delays (500ms-1000ms)
- **After**: Random delays (1000ms-4000ms) that vary with each run
- **Why**: Humans don't interact with applications at constant intervals

### 2. **Mouse Movement Simulation**
- Added `humanClick()` function that:
  - Moves the mouse cursor to the element with randomized steps (5-15 steps)
  - Adds slight randomness to click position (±5 pixels)
  - Pauses briefly (100-300ms) before clicking
- **Why**: Humans move their cursor before clicking, not instant teleportation

### 3. **Realistic Typing Speed**
- Added `humanType()` function that:
  - Types character-by-character with variable delays (50-150ms per character)
  - Pauses before starting to type (200-500ms)
- **Why**: Humans type at variable speeds, not instantly

### 4. **Scrolling Behavior**
- Added `humanScroll()` function that:
  - Scrolls random amounts (100-400 pixels)
  - Pauses after scrolling (300-800ms)
- **Why**: Humans scroll to view content and orient themselves

### 5. **Observation Pauses**
- Added delays after major actions to simulate:
  - Reading page content (2000-4000ms)
  - Reviewing changes (1500-3000ms)
  - Observing results (1500-2500ms)
- **Why**: Humans take time to read and process information

## Updated Execution Times

### Scenario A - Simple (100 items)
- **Before**: ~2-5 seconds
- **After**: ~30-60 seconds
- **Actions**: Load → Add items → Filter → Navigate 3 pages

### Scenario B - Medium (1,000 items)
- **Before**: ~10-20 seconds
- **After**: ~60-120 seconds (1-2 minutes)
- **Actions**: Load → Add 1,000 items → Filter → Sort → Refresh widgets → Form submission

### Scenario C - Complex (5,000 items)
- **Before**: ~30-60 seconds
- **After**: ~120-180 seconds (2-3 minutes)
- **Actions**: Load → Add 5,000 items → Filter → Sort → Multiple widget refreshes → Navigation sequence

## Helper Functions Added

```javascript
// Random delay generator
function randomDelay(min, max)

// Human-like wait with random duration
async function humanWait(page, minMs = 1000, maxMs = 3000)

// Click with mouse movement
async function humanClick(page, selector)

// Type with variable speed (Scenario B only)
async function humanType(page, selector, text)

// Scroll with random amount
async function humanScroll(page)
```

## Benefits for Energy Measurement

1. **More Realistic Data**: Energy consumption reflects actual user behavior
2. **Better Comparisons**: All frameworks tested under same human-like conditions
3. **Longer Measurement Windows**: More data points for HWiNFO to capture
4. **Reduced Variance**: Random delays help avoid timing artifacts
5. **Real-World Relevance**: Results are more applicable to production scenarios

## Example Behavior Pattern

**Before (Robot-like)**:
```
Load page → Wait 1s → Click → Wait 0.5s → Click → Wait 0.5s → Done
Total: ~3 seconds
```

**After (Human-like)**:
```
Load page → Read (2-4s) → Scroll → 
Move mouse → Pause → Click → Wait (1.5-3s) → Scroll → 
Move mouse → Pause → Click → Read (2-3.5s) → Done
Total: ~30-60 seconds
```

## Running the Tests

The scripts work exactly the same way as before:

```bash
# Run individual scenario
node scenario-a-simple.js react 3000
node scenario-b-medium.js vue 8080
node scenario-c-complex.js svelte 5000

# Run all scenarios (if you have a batch script)
.\run-all-scenarios.bat
```

The only difference is that they will now take longer to complete, providing more realistic energy measurements.
