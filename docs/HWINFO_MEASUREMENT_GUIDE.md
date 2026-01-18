# HWiNFO Energy Measurement Guide

## 🎯 Quick Start - Measure All Applications

### Step 1: Configure HWiNFO (One-Time Setup)

1. **Open HWiNFO64** (Run as Administrator)
   - If you see a welcome screen, click "Sensors-only" mode
   - Or click the "Sensors" button in the main window

2. **Configure Sensors Window**
   - You should now see the "Sensors" window with lots of data
   - This shows real-time monitoring of your system

3. **Select Important Sensors to Log**

   For energy measurement, you need these key sensors:

   **CPU Power:**
   - Look for: `CPU Package Power` (Intel) or `Package Power` (AMD)
   - Look for: `CPU Cores Power`
   - Look for: `CPU Graphics Power` (if available)

   **GPU Power (if you have dedicated GPU):**
   - Look for: `GPU Power` or `GPU Chip Power`
   
   **Memory:**
   - Look for: `Memory Power` (if available)
   
   **Temperature (for reference):**
   - `CPU Package Temperature`
   - `GPU Temperature`

4. **Start Logging**
   - Right-click anywhere in the Sensors window
   - Select `Logging` → `Start Logging`
   - Choose a location to save (I recommend: `c:\xampp\htdocs\frontend-energy-study\measurements\hwinfo-logs\`)
   - File format: CSV
   - Click "Start"

---

## 📊 Step 2: Run Measurements

### Automated Approach (Recommended)

I've created a script to automate the entire measurement process:

```bash
cd c:\xampp\htdocs\frontend-energy-study\test-scripts
node run-all-measurements.js
```

This will:
1. Prompt you to start HWiNFO logging
2. Run all scenarios for all frameworks
3. Prompt you to stop HWiNFO logging
4. Save all performance data

### Manual Approach

For each framework, run these commands:

**React (Port 3000):**
```bash
cd test-scripts

# Start HWiNFO logging NOW (see Step 1)

# Scenario A - Simple (100 items)
node scenario-a-simple.js react 3000

# Wait 2 minutes for cooldown
timeout /t 120

# Scenario B - Medium (1,000 items)
node scenario-b-medium.js react 3000

# Wait 2 minutes
timeout /t 120

# Scenario C - Complex (5,000 items)
node scenario-c-complex.js react 3000

# Stop HWiNFO logging
```

**Vue (Port 8080):**
```bash
# Start NEW HWiNFO logging session
node scenario-a-simple.js vue 8080
timeout /t 120
node scenario-b-medium.js vue 8080
timeout /t 120
node scenario-c-complex.js vue 8080
# Stop logging
```

**Svelte (Port 5173):**
```bash
# Start NEW HWiNFO logging session
node scenario-a-simple.js svelte 5173
timeout /t 120
node scenario-b-medium.js svelte 5173
timeout /t 120
node scenario-c-complex.js svelte 5173
# Stop logging
```

**Angular (Port 4200):**
```bash
# Start NEW HWiNFO logging session
node scenario-a-simple.js angular 4200
timeout /t 120
node scenario-b-medium.js angular 4200
timeout /t 120
node scenario-c-complex.js angular 4200
# Stop logging
```

---

## 📁 Step 3: Organize Your Data

After each framework's measurements, you'll have:

1. **HWiNFO CSV file** with power readings
2. **JSON files** in `measurements/[framework]/` with performance timings

Rename your HWiNFO CSV files clearly:
```
measurements/hwinfo-logs/
├── react-simple-2026-01-11-15-30.csv
├── react-medium-2026-01-11-15-35.csv
├── react-complex-2026-01-11-15-40.csv
├── vue-simple-2026-01-11-15-45.csv
├── vue-medium-2026-01-11-15-50.csv
└── ... etc
```

---

## 🔬 Step 4: Analyze HWiNFO Data

### Understanding the CSV Format

HWiNFO CSV files look like this:

```csv
Date,Time,CPU Package Power [W],CPU Cores Power [W],CPU Graphics Power [W],GPU Power [W],...
2026-01-11,15:30:00,25.5,18.2,5.1,35.2,...
2026-01-11,15:30:01,28.3,20.1,5.8,38.5,...
2026-01-11,15:30:02,45.7,35.2,7.2,65.3,...
```

### Calculate Energy Consumption

**Formula:**
```
Energy (Joules) = Average Power (Watts) × Duration (seconds)
```

**Example Calculation:**

1. Open the CSV in Excel or Google Sheets
2. Find the time range when your test ran (check the JSON file for exact timestamps)
3. Calculate average power during that period:
   ```
   Average CPU Power = AVERAGE(C2:C100)  // Adjust range
   Average GPU Power = AVERAGE(F2:F100)
   Total Average Power = CPU + GPU
   ```
4. Get duration from your JSON file (e.g., 3.245 seconds)
5. Calculate energy:
   ```
   Energy = Total Average Power × Duration
   ```

### Using Python for Analysis

I'll create a Python script to automate this:

```bash
cd analysis
python analyze-hwinfo.py
```

This will:
- Read all HWiNFO CSV files
- Match timestamps with performance JSON files
- Calculate energy consumption for each test
- Generate comparison charts
- Export results to Excel

---

## 📈 Step 5: Best Practices

### Before Each Measurement Session

1. **Close unnecessary applications**
   - Close browsers (except the test browser)
   - Close Slack, Discord, etc.
   - Close background apps

2. **Set Windows Power Plan**
   ```powershell
   # Run in PowerShell as Administrator
   powercfg /setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c
   # This sets "High Performance" mode
   ```

3. **Disable Windows Updates**
   - Settings → Windows Update → Pause updates for 7 days

4. **Let system stabilize**
   - Wait 5 minutes after boot
   - Check CPU usage is < 5% idle

### During Measurements

1. **Don't touch the computer**
   - Let the scripts run automatically
   - Don't move the mouse or press keys

2. **Monitor HWiNFO**
   - Keep HWiNFO Sensors window visible
   - Verify logging is active (green indicator)

3. **Note any anomalies**
   - Windows updates
   - Antivirus scans
   - Fan speed changes

### Repetitions for Statistical Validity

For academic research:
- **Minimum**: 10 runs per framework per scenario
- **Recommended**: 30 runs per framework per scenario
- **Best**: 50+ runs per framework per scenario

Run measurements:
- At the same time each day
- After system has stabilized
- With consistent ambient temperature

---

## 🎯 Expected Results

After completing all measurements, you should have:

### Performance Data (JSON)
```
measurements/
├── react/
│   ├── simple.json (10-30 runs)
│   ├── medium.json (10-30 runs)
│   └── complex.json (10-30 runs)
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

### Energy Data (CSV)
```
measurements/hwinfo-logs/
├── react-simple-run1.csv
├── react-simple-run2.csv
├── ... (10-30 files per scenario)
├── vue-simple-run1.csv
└── ... etc
```

---

## 🔧 Troubleshooting

### HWiNFO doesn't show power sensors

**Solution 1:** Update HWiNFO
- Download latest version from https://www.hwinfo.com/download/

**Solution 2:** Check CPU support
- Intel: Need RAPL support (Core i5/i7/i9 6th gen+)
- AMD: Need Ryzen 3000+ series

**Solution 3:** Run as Administrator
- Right-click HWiNFO → Run as Administrator

### CSV file is too large

**Solution:** Reduce logging interval
- HWiNFO → Sensors → Settings (gear icon)
- Change "Polling Period" from 1000ms to 2000ms (2 seconds)

### Can't correlate timestamps

**Solution:** Use the automation script
- It records exact start/stop times
- Matches HWiNFO logs with performance data automatically

---

## 📊 Sample Data Analysis

### Example Results Table

| Framework | Scenario | Avg Power (W) | Duration (s) | Energy (J) | Std Dev |
|-----------|----------|---------------|--------------|------------|---------|
| React     | Simple   | 45.2          | 3.24         | 146.4      | ±8.2    |
| React     | Medium   | 52.8          | 8.15         | 430.3      | ±12.5   |
| React     | Complex  | 68.5          | 15.32        | 1049.4     | ±18.7   |
| Vue       | Simple   | 42.1          | 3.18         | 133.9      | ±7.5    |
| Vue       | Medium   | 48.3          | 7.92         | 382.5      | ±11.2   |
| Vue       | Complex  | 63.2          | 14.85        | 938.5      | ±16.3   |
| Svelte    | Simple   | 38.5          | 2.95         | 113.6      | ±6.8    |
| Svelte    | Medium   | 44.7          | 7.45         | 333.0      | ±9.8    |
| Svelte    | Complex  | 58.9          | 13.72        | 808.1      | ±14.5   |
| Angular   | Simple   | 48.3          | 3.52         | 170.0      | ±9.1    |
| Angular   | Medium   | 55.6          | 8.78         | 488.2      | ±13.8   |
| Angular   | Complex  | 72.1          | 16.45        | 1186.0     | ±20.2   |

---

## 🚀 Next Steps

1. ✅ **Start HWiNFO logging** (see Step 1)
2. ✅ **Run automated measurements** (see Step 2)
3. ⚠️ **Analyze data** (use Python script in Step 4)
4. ⚠️ **Generate charts** (analysis script creates these)
5. ⚠️ **Write conclusions** (which framework is most energy-efficient?)

---

## 📞 Need Help?

Common issues and solutions are in the Troubleshooting section above.

For the automation script, run:
```bash
node run-all-measurements.js --help
```
