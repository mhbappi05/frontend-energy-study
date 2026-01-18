# 🌍 Carbon Footprint - Quick Reference

## Formula

```
CO₂ (grams) = Energy (Joules) ÷ 3,600,000 × Carbon Intensity (g CO₂/kWh)
```

## Bangladesh Carbon Intensity

**632 g CO₂/kWh**

## Quick Calculation

### Example: React Simple Test
- Energy: 146.7 J
- CO₂: 146.7 ÷ 3,600,000 × 632 = **0.0258 grams** (25.8 mg)

### Scaling
- **1,000 users:** 25.8 grams
- **1 million users:** 25.8 kg
- **Annual (1M users):** 9,417 kg = **9.4 tons CO₂**

## Real-World Equivalents

**1 kg CO₂ =**
- 🚗 Driving 5 km
- 📱 Charging smartphone 120 times
- 🌳 Requires 1/22 of a tree for 1 year

**1 ton CO₂ =**
- 🚗 Driving 5,000 km
- ✈️ NYC to London flight (round trip)
- 🌳 Requires 45 trees for 1 year

## Commands

### Calculate Carbon Footprint
```bash
cd analysis
python calculate-carbon-footprint.py --region bangladesh
```

### With Custom Carbon Intensity
```bash
python calculate-carbon-footprint.py --carbon-intensity 632
```

### Scale to Users
```bash
python calculate-carbon-footprint.py --users 1000000
```

## Regional Carbon Intensities

| Region | g CO₂/kWh |
|--------|-----------|
| Bangladesh | 632 |
| India | 708 |
| China | 555 |
| USA | 386 |
| EU | 275 |
| France | 52 |
| Norway | 18 |

## Workflow

1. **Measure Energy** → HWiNFO + test scripts
2. **Analyze Energy** → `python analyze-hwinfo.py`
3. **Calculate Carbon** → `python calculate-carbon-footprint.py`
4. **View Results** → `results/carbon_footprint_report.md`

## Output Files

- `carbon_footprint_summary.csv` - All data
- `carbon_footprint_report.md` - Detailed report
- `carbon_comparison.png` - Framework comparison
- `carbon_annual.png` - Annual emissions
- `carbon_heatmap.png` - Visual heatmap
