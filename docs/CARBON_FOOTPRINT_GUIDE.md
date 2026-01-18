# Carbon Footprint Calculation Guide

## 🌍 Overview

This guide explains how to calculate the carbon footprint (CO₂ emissions) of your React, Vue, Svelte, and Angular applications based on their energy consumption.

---

## 📊 The Calculation Formula

### Basic Formula

```
CO₂ Emissions (grams) = Energy (kWh) × Carbon Intensity (g CO₂/kWh)
```

### Step-by-Step Conversion

1. **Measure Energy in Joules** (from HWiNFO)
   ```
   Energy (J) = Average Power (W) × Duration (s)
   ```

2. **Convert Joules to Kilowatt-hours**
   ```
   Energy (kWh) = Energy (J) ÷ 3,600,000
   ```

3. **Calculate CO₂ Emissions**
   ```
   CO₂ (grams) = Energy (kWh) × Carbon Intensity
   ```

---

## 🌐 Carbon Intensity by Region

Carbon intensity varies significantly by location based on the electricity grid's energy mix.

### Global Average Carbon Intensities (2024)

| Region/Country | Carbon Intensity (g CO₂/kWh) | Primary Energy Sources |
|----------------|------------------------------|------------------------|
| **Global Average** | 475 | Mixed |
| **Bangladesh** | 632 | Coal (62%), Gas (36%) |
| **India** | 708 | Coal (75%) |
| **China** | 555 | Coal (60%) |
| **United States** | 386 | Gas (40%), Coal (20%), Nuclear (20%) |
| **European Union** | 275 | Mixed renewables |
| **Germany** | 348 | Mixed |
| **France** | 52 | Nuclear (70%), Renewables |
| **United Kingdom** | 233 | Gas, Wind, Nuclear |
| **Norway** | 18 | Hydroelectric (95%) |
| **Iceland** | 12 | Geothermal, Hydro |
| **Australia** | 510 | Coal (50%), Gas (20%) |
| **Japan** | 462 | Gas, Coal, Nuclear |
| **Canada** | 120 | Hydro (60%), Nuclear (15%) |
| **Brazil** | 82 | Hydro (65%), Renewables |

**Source:** International Energy Agency (IEA), 2024

### Finding Your Local Carbon Intensity

1. **Electricity Maps**: https://app.electricitymaps.com/
   - Real-time carbon intensity by region
   - Historical data available

2. **Your Utility Company**: Check your electricity provider's website
   - Many publish their energy mix
   - Calculate weighted average

3. **National Grid Data**: Government energy departments
   - EPA (USA): https://www.epa.gov/egrid
   - UK: https://carbonintensity.org.uk/

---

## 🧮 Example Calculation

### Scenario: React Simple Test in Bangladesh

**Measured Data:**
- Average Power: 45.2 W
- Duration: 3.245 seconds
- Energy: 146.7 Joules

**Step 1: Convert to kWh**
```
Energy (kWh) = 146.7 J ÷ 3,600,000
             = 0.00004075 kWh
```

**Step 2: Calculate CO₂ Emissions**
```
CO₂ (grams) = 0.00004075 kWh × 632 g CO₂/kWh
            = 0.02575 grams CO₂
            = 25.75 milligrams CO₂
```

### Scaling to Real-World Usage

**Per 1,000 Users:**
```
CO₂ per 1,000 users = 25.75 mg × 1,000
                    = 25.75 grams CO₂
```

**Per 1 Million Users:**
```
CO₂ per 1M users = 25.75 mg × 1,000,000
                 = 25.75 kilograms CO₂
```

**Annual Impact (1M users, daily usage):**
```
Annual CO₂ = 25.75 kg × 365 days
           = 9,398.75 kg CO₂
           = 9.4 metric tons CO₂
```

---

## 📈 Comparison Metrics

### Put It in Perspective

**1 gram of CO₂ is equivalent to:**
- Driving a car for 5 meters (0.003 miles)
- Charging a smartphone 1.2 times
- Running a 60W light bulb for 3.5 minutes

**1 kilogram of CO₂ is equivalent to:**
- Driving a car for 5 km (3.1 miles)
- Charging a laptop 120 times
- Running a refrigerator for 1 day

**1 metric ton of CO₂ is equivalent to:**
- Driving a car for 5,000 km (3,100 miles)
- Flying from New York to London (round trip)
- Average person's emissions for 2 months

---

## 🎯 Framework Comparison Example

### Hypothetical Results (Bangladesh Grid)

| Framework | Scenario | Energy (J) | Energy (kWh) | CO₂ (mg) | CO₂ per 1M users (kg) |
|-----------|----------|------------|--------------|----------|----------------------|
| React | Simple | 146.7 | 0.00004075 | 25.75 | 25.75 |
| React | Medium | 430.3 | 0.00011953 | 75.54 | 75.54 |
| React | Complex | 1049.4 | 0.00029150 | 184.23 | 184.23 |
| Vue | Simple | 133.9 | 0.00003719 | 23.50 | 23.50 |
| Vue | Medium | 382.5 | 0.00010625 | 67.15 | 67.15 |
| Vue | Complex | 938.5 | 0.00026069 | 164.76 | 164.76 |
| Svelte | Simple | 113.6 | 0.00003156 | 19.94 | 19.94 |
| Svelte | Medium | 333.0 | 0.00009250 | 58.46 | 58.46 |
| Svelte | Complex | 808.1 | 0.00022447 | 141.87 | 141.87 |
| Angular | Simple | 170.0 | 0.00004722 | 29.84 | 29.84 |
| Angular | Medium | 488.2 | 0.00013561 | 85.71 | 85.71 |
| Angular | Complex | 1186.0 | 0.00032944 | 208.21 | 208.21 |

### Key Insights

**Most Energy Efficient (Simple Scenario):**
1. Svelte: 19.94 mg CO₂
2. Vue: 23.50 mg CO₂
3. React: 25.75 mg CO₂
4. Angular: 29.84 mg CO₂

**Carbon Savings (Svelte vs Angular):**
```
Savings = 29.84 - 19.94 = 9.9 mg CO₂ per execution
Per 1M users = 9.9 kg CO₂
Annual (1M users) = 3,613.5 kg CO₂ = 3.6 metric tons
```

**Equivalent to:**
- Taking 2 cars off the road for a year
- Planting 165 trees

---

## 🔧 Automated Calculation

I've created a Python script to automatically calculate carbon footprint from your measurements.

### Usage

```bash
cd analysis
python calculate-carbon-footprint.py
```

### Options

```bash
# Use specific carbon intensity (Bangladesh)
python calculate-carbon-footprint.py --carbon-intensity 632

# Use specific region
python calculate-carbon-footprint.py --region bangladesh

# Scale to user count
python calculate-carbon-footprint.py --users 1000000

# Export to Excel
python calculate-carbon-footprint.py --export excel
```

---

## 📊 What the Script Generates

### 1. Carbon Footprint Summary CSV
```
results/carbon_footprint_summary.csv
```

Contains:
- Framework and scenario
- Energy consumption (J, kWh)
- CO₂ emissions (mg, g, kg)
- Scaled emissions (per 1K, 10K, 100K, 1M users)
- Annual projections

### 2. Comparison Charts
```
results/carbon_comparison.png
results/carbon_by_scenario.png
results/carbon_scaling.png
```

Visual comparisons of:
- CO₂ emissions by framework
- Scaling with user count
- Annual impact projections

### 3. Detailed Report
```
results/carbon_footprint_report.md
```

Markdown report with:
- Executive summary
- Detailed calculations
- Real-world equivalents
- Recommendations

---

## 🌱 Carbon Offset Recommendations

### How to Offset Your Application's Carbon Footprint

**Option 1: Tree Planting**
```
Trees needed = Annual CO₂ (tons) ÷ 0.022 tons/tree/year
```

Example: 9.4 tons CO₂ ÷ 0.022 = **427 trees**

**Option 2: Carbon Credits**
- Cost: ~$15-30 per ton CO₂
- Example: 9.4 tons × $20 = **$188/year**

**Option 3: Renewable Energy Credits (RECs)**
- Purchase renewable energy certificates
- Cost: ~$1-5 per MWh

### Carbon Offset Providers

1. **Gold Standard**: https://www.goldstandard.org/
2. **Verra (VCS)**: https://verra.org/
3. **Cool Effect**: https://www.cooleffect.org/
4. **Terrapass**: https://www.terrapass.com/

---

## 📝 Reporting Template

### For Academic Papers

```markdown
## Carbon Footprint Analysis

We measured the carbon footprint of four frontend frameworks 
(React, Vue, Svelte, Angular) using energy consumption data 
collected via HWiNFO64 on a [YOUR_SYSTEM_SPECS] system.

Energy measurements were converted to CO₂ emissions using the 
Bangladesh electricity grid carbon intensity of 632 g CO₂/kWh 
(IEA, 2024).

### Results

For the simple scenario (100 items):
- Svelte: 19.94 mg CO₂ (most efficient)
- Vue: 23.50 mg CO₂ (18% more than Svelte)
- React: 25.75 mg CO₂ (29% more than Svelte)
- Angular: 29.84 mg CO₂ (50% more than Svelte)

Scaled to 1 million users performing daily operations, Svelte 
would produce 3.6 metric tons less CO₂ annually compared to 
Angular, equivalent to removing 2 cars from the road.
```

---

## 🎯 Best Practices

### For Accurate Carbon Footprint Calculation

1. **Use Local Carbon Intensity**
   - Don't use global average if you know your region
   - Check for time-of-day variations
   - Consider seasonal changes

2. **Account for Full System**
   - Include server-side rendering (if applicable)
   - Include API calls and database queries
   - Include CDN and hosting infrastructure

3. **Consider User Location**
   - Users in different regions have different grid intensities
   - Weight by user distribution if known

4. **Include Development Emissions**
   - Build process energy
   - CI/CD pipeline
   - Developer workstations

5. **Report Transparently**
   - State your assumptions
   - Show calculation methodology
   - Provide uncertainty ranges

---

## 📚 Additional Resources

### Research Papers
- "Energy Efficiency of JavaScript Frameworks" (2023)
- "Carbon-Aware Computing" - Microsoft Research
- "Sustainable Web Design" - W3C

### Tools
- **Website Carbon Calculator**: https://www.websitecarbon.com/
- **Green Web Foundation**: https://www.thegreenwebfoundation.org/
- **CO2.js**: JavaScript library for carbon estimation

### Standards
- **ISO 14064**: Greenhouse gas accounting
- **GHG Protocol**: Corporate carbon accounting standard

---

## 🚀 Next Steps

1. ✅ **Measure energy** using HWiNFO (see HWINFO_MEASUREMENT_GUIDE.md)
2. ✅ **Run carbon calculator** (see below)
3. ⚠️ **Analyze results** and compare frameworks
4. ⚠️ **Report findings** in your research
5. ⚠️ **Consider carbon offsets** for your application

---

## 💡 Quick Start

```bash
# 1. Measure energy (if not done yet)
cd test-scripts
.\start-energy-monitor.bat

# 2. Calculate carbon footprint
cd analysis
python calculate-carbon-footprint.py --region bangladesh

# 3. View results
cd results
# Open carbon_footprint_summary.csv
# Open carbon_comparison.png
```

---

**Remember:** Every joule of energy saved reduces carbon emissions. 
Choosing an energy-efficient framework contributes to a more sustainable web!
