"""
Normalized HWiNFO Energy Data Analyzer

This script ensures fair comparison by using the same number of data points
for all frameworks and scenarios.
"""

import pandas as pd
import numpy as np
import json
import os
import glob
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns

# Configuration
MEASUREMENTS_DIR = os.path.join('..', 'measurements')
HWINFO_LOGS_DIR = os.path.join(MEASUREMENTS_DIR, 'hwinfo-logs')
OUTPUT_DIR = os.path.join('..', 'results')

# Ensure output directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Set plotting style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)


def parse_hwinfo_csv(csv_path):
    """Parse HWiNFO CSV file and extract power measurements."""
    encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
    
    df = None
    for encoding in encodings:
        try:
            df = pd.read_csv(csv_path, encoding=encoding, on_bad_lines='skip')
            print(f"  [OK] Read CSV with {encoding} encoding")
            break
        except:
            continue
    
    if df is None:
        print(f"  [ERROR] Could not read CSV file: {csv_path}")
        return None
    
    try:
        # Combine Date and Time columns
        if 'Date' in df.columns and 'Time' in df.columns:
            df['DateTime'] = pd.to_datetime(df['Date'] + ' ' + df['Time'], 
                                          format='mixed', errors='coerce')
        elif 'Time' in df.columns:
            df['DateTime'] = pd.to_datetime(df['Time'], errors='coerce')
        
        df = df.dropna(subset=['DateTime'])
        
        if len(df) == 0:
            print("  [ERROR] No valid timestamps found")
            return None
        
        # Find power columns
        power_columns = [col for col in df.columns if 'Power' in col and '[W]' in col]
        
        if not power_columns:
            print("  [ERROR] No power columns found")
            return None
        
        # Convert to numeric
        for col in power_columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        print(f"  [OK] Found {len(power_columns)} power columns, {len(df)} data points")
        
        return df, power_columns
    
    except Exception as e:
        print(f"  [ERROR] Error parsing: {e}")
        return None


def calculate_energy_normalized(df, power_columns, num_samples=None):
    """
    Calculate energy using a fixed number of samples for fair comparison.
    
    If num_samples is specified, use only the first N samples.
    Otherwise, use all available samples.
    """
    if num_samples and len(df) > num_samples:
        df_filtered = df.head(num_samples)
        print(f"  [WARN] Normalized to {num_samples} samples (had {len(df)})")
    else:
        df_filtered = df
    
    if len(df_filtered) < 2:
        return None
    
    # Calculate average power for each component
    power_stats = {}
    for col in power_columns:
        if col in df_filtered.columns:
            power_stats[col] = {
                'mean': df_filtered[col].mean(),
                'std': df_filtered[col].std(),
                'min': df_filtered[col].min(),
                'max': df_filtered[col].max()
            }
    
    # Calculate total average power
    total_avg_power = sum(stats['mean'] for stats in power_stats.values())
    
    # Calculate duration in seconds
    duration_seconds = (df_filtered['DateTime'].max() - df_filtered['DateTime'].min()).total_seconds()
    
    # Calculate energy in Joules
    energy_joules = total_avg_power * duration_seconds
    
    return {
        'energy_joules': energy_joules,
        'avg_power_watts': total_avg_power,
        'duration_seconds': duration_seconds,
        'num_samples': len(df_filtered),
        'power_components': power_stats
    }


def analyze_all_measurements():
    """Analyze all measurements and find minimum sample count."""
    print("\n" + "="*60)
    print("  STEP 1: SCANNING ALL MEASUREMENTS")
    print("="*60 + "\n")
    
    csv_files = glob.glob(os.path.join(HWINFO_LOGS_DIR, '*.CSV'))
    
    if not csv_files:
        csv_files = glob.glob(os.path.join(HWINFO_LOGS_DIR, '*.csv'))
    
    print(f"Found {len(csv_files)} CSV files\n")
    
    sample_counts = {}
    
    for csv_file in csv_files:
        filename = os.path.basename(csv_file)
        print(f"Scanning: {filename}")
        
        parsed = parse_hwinfo_csv(csv_file)
        if parsed:
            df, _ = parsed
            sample_counts[filename] = len(df)
    
    if not sample_counts:
        print("\n✗ No valid CSV files found!")
        return None
    
    min_samples = min(sample_counts.values())
    max_samples = max(sample_counts.values())
    
    print(f"\n{'='*60}")
    print(f"Sample Count Range: {min_samples} - {max_samples}")
    print(f"Using {min_samples} samples for normalized comparison")
    print("="*60)
    
    return min_samples


def analyze_framework_scenario_normalized(framework, scenario, num_samples):
    """Analyze measurements with normalized sample count."""
    print(f"\n{'='*60}")
    print(f"Analyzing: {framework.upper()} - {scenario.upper()}")
    print('='*60)
    
    pattern = os.path.join(HWINFO_LOGS_DIR, f'{framework}-{scenario}-*.CSV')
    csv_files = glob.glob(pattern)
    
    if not csv_files:
        pattern = os.path.join(HWINFO_LOGS_DIR, f'{framework}-{scenario}-*.csv')
        csv_files = glob.glob(pattern)
    
    if not csv_files:
        print(f"  [ERROR] No files found")
        return None
    
    print(f"  [OK] Found {len(csv_files)} file(s)")
    
    results = []
    
    for csv_file in csv_files:
        print(f"\nProcessing: {os.path.basename(csv_file)}")
        
        parsed = parse_hwinfo_csv(csv_file)
        if parsed is None:
            continue
        
        df, power_columns = parsed
        
        # Calculate energy with normalized sample count
        energy_data = calculate_energy_normalized(df, power_columns, num_samples)
        
        if energy_data:
            results.append({
                'file': os.path.basename(csv_file),
                **energy_data
            })
            
            print(f"  [OK] Energy: {energy_data['energy_joules']:.2f} J")
            print(f"  [OK] Avg Power: {energy_data['avg_power_watts']:.2f} W")
            print(f"  [OK] Duration: {energy_data['duration_seconds']:.2f} s")
            print(f"  [OK] Samples: {energy_data['num_samples']}")
    
    return results


def generate_normalized_summary(all_results):
    """Generate summary with normalized data."""
    print("\n" + "="*60)
    print("  NORMALIZED SUMMARY REPORT")
    print("="*60 + "\n")
    
    summary_data = []
    
    for framework in ['react', 'vue', 'svelte', 'angular']:
        for scenario in ['simple', 'medium', 'complex']:
            key = f"{framework}_{scenario}"
            if key in all_results and all_results[key]:
                results = all_results[key]
                
                energies = [r['energy_joules'] for r in results]
                powers = [r['avg_power_watts'] for r in results]
                durations = [r['duration_seconds'] for r in results]
                
                summary_data.append({
                    'Framework': framework.capitalize(),
                    'Scenario': scenario.capitalize(),
                    'Runs': len(results),
                    'Avg Energy (J)': np.mean(energies),
                    'Std Energy (J)': np.std(energies),
                    'Avg Power (W)': np.mean(powers),
                    'Std Power (W)': np.std(powers),
                    'Avg Duration (s)': np.mean(durations),
                    'Std Duration (s)': np.std(durations)
                })
    
    df_summary = pd.DataFrame(summary_data)
    
    if len(df_summary) > 0:
        print(df_summary.to_string(index=False))
        
        # Save to CSV
        output_path = os.path.join(OUTPUT_DIR, 'energy_summary_normalized.csv')
        df_summary.to_csv(output_path, index=False)
        print(f"\n[OK] Normalized summary saved to: {output_path}")
        
        return df_summary
    else:
        print("[ERROR] No data to summarize")
        return None


def main():
    """Main analysis function."""
    print("\n" + "="*60)
    print("  NORMALIZED HWINFO ENERGY ANALYZER")
    print("  (Equal Data Points for Fair Comparison)")
    print("="*60)
    
    # Step 1: Find minimum sample count
    min_samples = analyze_all_measurements()
    
    if min_samples is None:
        return
    
    # Step 2: Analyze with normalized sample count
    print("\n" + "="*60)
    print("  STEP 2: NORMALIZED ANALYSIS")
    print("="*60)
    
    all_results = {}
    frameworks = ['react', 'vue', 'svelte', 'angular']
    scenarios = ['simple', 'medium', 'complex']
    
    for framework in frameworks:
        for scenario in scenarios:
            results = analyze_framework_scenario_normalized(framework, scenario, min_samples)
            if results:
                all_results[f"{framework}_{scenario}"] = results
    
    # Step 3: Generate summary
    df_summary = generate_normalized_summary(all_results)
    
    print("\n" + "="*60)
    print("  [OK] NORMALIZED ANALYSIS COMPLETE!")
    print("="*60 + "\n")


if __name__ == '__main__':
    main()
