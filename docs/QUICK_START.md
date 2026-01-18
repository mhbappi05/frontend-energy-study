# HWiNFO Energy Measurement - Quick Reference

## 🚀 Quick Start (3 Steps)

### Step 1: Open HWiNFO
1. Run **HWiNFO64** as Administrator
2. Click **"Sensors"** button
3. Keep the Sensors window open

### Step 2: Run Automated Measurements
```powershell
cd test-scripts
.\start-energy-monitor.bat
```

**Note:** In PowerShell, use `.\` before the batch file name.

Choose option 1 to run all measurements automatically.

### Step 3: Analyze Results
```bash
cd analysis
python analyze-hwinfo.py
```

---

## 📋 What the Automation Does

The `run-all-measurements.js` script will:

1. **Prompt you** to start HWiNFO logging before each test
2. **Run the test** scenario automatically
3. **Prompt you** to stop HWiNFO logging after each test
4. **Wait for cooldown** between tests (2-4 minutes)
5. **Repeat** for all frameworks and scenarios
6. **Log everything** to a session file

---

## 🎯 HWiNFO Logging Steps

### To START logging:
1. Right-click in HWiNFO Sensors window
2. Select: **Logging → Start Logging**
3. Save as: `hwinfo-logs/[framework]-[scenario]-run1.csv`
4. Click **"Start"**

### To STOP logging:
1. Right-click in HWiNFO Sensors window
2. Select: **Logging → Stop Logging**
3. Verify file was saved

---

## 📊 Important Sensors to Monitor

Look for these in HWiNFO Sensors window:

### CPU Power (Required)
- ✅ **CPU Package Power [W]**
- ✅ **CPU Cores Power [W]**
- ⚠️ **CPU Graphics Power [W]** (if available)

### GPU Power (If you have dedicated GPU)
- ✅ **GPU Power [W]** or **GPU Chip Power [W]**

### Temperature (For reference)
- ℹ️ **CPU Package Temperature [°C]**
- ℹ️ **GPU Temperature [°C]**

---

## 📁 File Naming Convention

Save your HWiNFO CSV files with this naming pattern:

```
[framework]-[scenario]-run[number].csv
```

**Examples:**
- `react-simple-run1.csv`
- `react-simple-run2.csv`
- `react-medium-run1.csv`
- `vue-simple-run1.csv`
- `svelte-complex-run1.csv`

---

## 🔄 Typical Workflow

### For 1 Complete Run (All Frameworks):

**Total Time:** ~2-3 hours

1. Start the automation script
2. When prompted, start HWiNFO logging
3. Wait for test to complete (~30 seconds)
4. When prompted, stop HWiNFO logging
5. Wait for cooldown (2-4 minutes)
6. Repeat for next scenario
7. Repeat for next framework

### For 10 Runs (Statistical Validity):

**Total Time:** ~20-30 hours (spread over multiple days)

```bash
node run-all-measurements.js --runs 10
```

**Recommendation:** Run 3-5 runs per day over 3-5 days

---

## 📈 Expected Results

After measurements, you'll have:

### Performance Data
```
measurements/
├── react/
│   ├── simple.json
│   ├── medium.json
│   └── complex.json
├── vue/
├── svelte/
└── angular/
```

### Energy Data
```
measurements/hwinfo-logs/
├── react-simple-run1.csv
├── react-simple-run2.csv
├── react-medium-run1.csv
├── ... (36 files for 1 complete run)
└── session-2026-01-11T15-30-00.log
```

### Analysis Results
```
results/
├── energy_summary.csv
├── energy_comparison.png
├── power_comparison.png
└── energy_heatmap.png
```

---

## 🛠️ Troubleshooting

### "No power columns found in CSV"
**Solution:** Make sure HWiNFO is showing power sensors
- Update HWiNFO to latest version
- Run as Administrator
- Check if your CPU supports power monitoring (Intel 6th gen+, AMD Ryzen 3000+)

### "Script fails to click buttons"
**Solution:** Check if the application is loaded correctly
- Verify the framework is running on the correct port
- Check browser console for errors
- Try running the test manually first

### "Cooldown takes too long"
**Solution:** You can adjust cooldown times
- Edit `run-all-measurements.js`
- Change `cooldown` values in `SCENARIOS` array
- Minimum recommended: 60 seconds

---

## 💡 Tips for Best Results

1. **Run at consistent times** - Same time each day
2. **Monitor CPU temperature** - Should be < 80°C
3. **Close background apps** - Discord, Slack, browsers
4. **Disable Windows updates** - Pause for 7 days
5. **Use AC power** - Don't run on battery
6. **Keep room temperature stable** - Affects CPU performance

---

## 📞 Commands Reference

### Run all measurements once:
```bash
cd test-scripts
node run-all-measurements.js
```

### Run specific framework:
```bash
node run-all-measurements.js --framework react
```

### Run 10 repetitions:
```bash
node run-all-measurements.js --runs 10
```

### Run 10 reps for one framework:
```bash
node run-all-measurements.js --framework vue --runs 10
```

### Analyze data:
```bash
cd analysis
python analyze-hwinfo.py
```

### Interactive menu:
```bash
cd test-scripts
start-energy-monitor.bat
```

---

## ✅ Checklist Before Starting

- [ ] All 4 frameworks are running
  - [ ] React: http://localhost:3000
  - [ ] Vue: http://localhost:8080
  - [ ] Svelte: http://localhost:5173
  - [ ] Angular: http://localhost:4200
- [ ] HWiNFO is open in Sensors mode
- [ ] HWiNFO shows power sensors (CPU Package Power, etc.)
- [ ] All unnecessary applications closed
- [ ] Windows updates paused
- [ ] Power plan set to "High Performance"
- [ ] Computer connected to AC power (if laptop)
- [ ] Measurements directory exists: `measurements/hwinfo-logs/`

---

**Ready to start?** Run: `cd test-scripts && start-energy-monitor.bat`
