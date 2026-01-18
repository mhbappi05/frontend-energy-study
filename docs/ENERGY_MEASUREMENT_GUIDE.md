# Energy Measurement Guide for Frontend Frameworks

## Overview

This guide explains how to measure energy consumption for your React, Vue, Angular, and Svelte applications on Windows.

## Quick Start

### Prerequisites
- ✅ All 4 frameworks running (React, Vue, Angular, Svelte)
- ✅ Test scripts ready (need minor fix - see below)
- ⚠️ Energy measurement tool (choose one below)

---

## Energy Measurement Tools for Windows

### Option 1: Intel Power Gadget (Recommended for Intel CPUs)

**Best for**: Intel processors with RAPL (Running Average Power Limit) support

**Installation**:
1. Download from: https://www.intel.com/content/www/us/en/developer/articles/tool/power-gadget.html
2. Install the application
3. Run as Administrator

**Usage**:
```bash
# Start logging before running tests
# Intel Power Gadget GUI → Click "Start Logging"
# File will be saved to: Documents\IntelPowerGadget\
```

**Pros**: 
- Free, accurate CPU power measurement
- Built-in logging to CSV
- Real-time monitoring

**Cons**: 
- Intel CPUs only
- Doesn't measure GPU or full system power

---

### Option 2: HWiNFO + Custom Logging

**Best for**: Detailed component-level monitoring

**Installation**:
1. Download HWiNFO: https://www.hwinfo.com/download/
2. Install and run as Administrator
3. Enable sensors and logging

**Usage**:
```bash
# 1. Open HWiNFO → Sensors
# 2. Right-click sensor window → Logging → Start Logging
# 3. Run your tests
# 4. Stop logging and save CSV
```

**Pros**:
- Supports AMD and Intel
- Monitors CPU, GPU, RAM, disk
- Free

**Cons**:
- Manual setup required
- Need to correlate timestamps with test runs

---

### Option 3: PowerTOP (via WSL2)

**Best for**: Linux-style RAPL measurements on Windows

**Installation**:
```bash
# Install WSL2 first
wsl --install

# In WSL2 Ubuntu:
sudo apt update
sudo apt install powertop
```

**Usage**:
```bash
# Run in WSL2
sudo powertop --csv=power_report.csv --time=60
```

**Pros**:
- Linux-compatible tool
- Good for academic research

**Cons**:
- Requires WSL2 setup
- May not capture Windows-specific overhead

---

### Option 4: External Power Meter (Most Accurate)

**Best for**: Whole-system power measurement

**Equipment Needed**:
- Kill-A-Watt meter (~$20-30)
- OR smart plug with energy monitoring (TP-Link Kasa, etc.)

**Usage**:
1. Plug laptop/desktop into power meter
2. Record baseline power (idle)
3. Run test scenarios
4. Record peak and average power
5. Calculate: `Energy = Average Power × Time`

**Pros**:
- Most accurate whole-system measurement
- Hardware-independent

**Cons**:
- Requires physical equipment
- Includes all system components (monitor, etc.)

---

## Recommended Measurement Methodology

### Setup Phase

1. **Prepare System**:
   ```bash
   # Close all unnecessary applications
   # Disable Windows updates
   # Set power plan to "High Performance"
   # Disable screen saver
   # Connect to AC power (laptops)
   ```

2. **Baseline Measurement** (10 minutes):
   - Measure idle power consumption
   - Record: CPU temp, fan speed, background processes

3. **Fix Test Scripts** (see below)

### Measurement Phase

For each framework (React, Vue, Angular, Svelte):

1. **Start Energy Monitoring Tool**
   - Intel Power Gadget: Start logging
   - HWiNFO: Start sensor logging
   - External meter: Note start time and reading

2. **Run Test Scenarios** (in order):
   ```bash
   cd test-scripts
   
   # Scenario A - Simple (100 items)
   node scenario-a-simple.js react 3000
   
   # Wait 2 minutes for cooldown
   
   # Scenario B - Medium (1,000 items)
   node scenario-b-medium.js react 3000
   
   # Wait 2 minutes for cooldown
   
   # Scenario C - Complex (5,000 items)
   node scenario-c-complex.js react 3000
   ```

3. **Stop Energy Monitoring**
   - Save logs with framework name and timestamp

4. **Cooldown** (2-5 minutes between frameworks)

5. **Repeat** for Vue (port 8080), Angular (port 51362), Svelte (port 5175)

### Repetition for Statistical Validity

- **Minimum**: 10 runs per framework per scenario
- **Recommended**: 30 runs per framework per scenario
- **Best**: 50+ runs per framework per scenario

Run at different times of day to account for:
- CPU temperature variations
- Background process variations
- Thermal throttling

---

## Data Collection Template

Create a spreadsheet with these columns:

| Framework | Scenario | Run# | Energy (J) | Avg Power (W) | Peak Power (W) | Duration (ms) | CPU Temp (°C) | Notes |
|-----------|----------|------|------------|---------------|----------------|---------------|---------------|-------|
| React | Simple | 1 | 125.5 | 45.2 | 62.1 | 3245 | 65 | - |
| React | Simple | 2 | 128.3 | 46.1 | 63.5 | 3198 | 66 | - |

---

## Calculating Energy Consumption

### From Power Logs

If your tool provides power readings (Watts) over time:

```
Energy (Joules) = ∫ Power(t) dt
                ≈ Average Power (W) × Duration (seconds)
```

**Example**:
- Average Power: 45.2 W
- Duration: 3.245 seconds
- Energy = 45.2 × 3.245 = **146.7 Joules**

### From External Meter

```
Energy (Wh) = (Final Reading - Initial Reading)
Energy (J) = Energy (Wh) × 3600
```

---

## Test Script Fix Required

The test scripts use deprecated `page.waitForTimeout()`. Replace with:

```javascript
// OLD (deprecated):
await page.waitForTimeout(1000);

// NEW (use this):
await new Promise(resolve => setTimeout(resolve, 1000));
```

I'll fix this for you in the next step.

---

## Expected Results Format

After measurements, you should have:

```
measurements/
├── react/
│   ├── simple.json (multiple runs)
│   ├── medium.json
│   └── complex.json
├── vue/
│   ├── simple.json
│   ├── medium.json
│   └── complex.json
├── angular/
│   ├── simple.json
│   ├── medium.json
│   └── complex.json
└── svelte/
    ├── simple.json
    ├── medium.json
    └── complex.json
```

Plus energy logs from your monitoring tool.

---

## Analysis

Once you have the data, use the provided Python analysis script:

```bash
cd analysis
python analyze.py
```

This will generate:
- Statistical comparisons
- Boxplots
- Correlation analysis
- Publication-ready graphs

---

## Recommended Approach for Your Study

**For Academic Research**:
1. Use **Intel Power Gadget** (if Intel CPU) or **HWiNFO**
2. Run **30 repetitions** per framework per scenario
3. Measure over **3-5 days** (10 runs per day)
4. Record **ambient temperature** and **CPU temperature**
5. Use **statistical tests** (Kruskal-Wallis, Mann-Whitney U)

**For Quick Comparison**:
1. Use **Intel Power Gadget** or **external meter**
2. Run **10 repetitions** per framework per scenario
3. Calculate **mean and standard deviation**
4. Create **comparison charts**

---

## Next Steps

1. ✅ Choose energy measurement tool
2. ⚠️ Fix test scripts (I'll do this next)
3. ⚠️ Run baseline measurements
4. ⚠️ Execute test scenarios with energy monitoring
5. ⚠️ Analyze results
