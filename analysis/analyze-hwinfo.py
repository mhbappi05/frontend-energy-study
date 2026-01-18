"""
HWiNFO Energy Data Analyzer

This script analyzes HWiNFO CSV logs and correlates them with performance JSON data
to calculate energy consumption for each test scenario.

Usage:
    python analyze-hwinfo.py
    python analyze-hwinfo.py --framework react
    python analyze-hwinfo.py --export excel
"""

import pandas as pd
import numpy as np
import json
import os
import sys
import glob
from datetime import datetime, timedelta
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
    """
    Parse HWiNFO CSV file and extract power measurements.
    
    HWiNFO CSV format:
    Date,Time,CPU Package Power [W],CPU Cores Power [W],GPU Power [W],...
    """
    # Try different encodings (HWiNFO uses special characters like ° for temperature)
    encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
    
    df = None
    for encoding in encodings:
        try:
            # Use on_bad_lines='skip' to handle inconsistent column counts
            df = pd.read_csv(csv_path, encoding=encoding, on_bad_lines='skip')
            print(f"Successfully read CSV with {encoding} encoding")
            break
        except UnicodeDecodeError:
            continue
        except Exception as e:
            print(f"Error with {encoding} encoding: {e}")
            continue
    
    if df is None:
        print(f"[ERROR] Could not read CSV file with any encoding: {csv_path}")
        return None
    
    try:
        # Combine Date and Time columns into a single datetime
        if 'Date' in df.columns and 'Time' in df.columns:
            try:
                # Try to parse with mixed format (handles different date formats)
                df['DateTime'] = pd.to_datetime(df['Date'] + ' ' + df['Time'], 
                                               format='mixed', 
                                               errors='coerce')
            except:
                # Fallback: try without format specification
                df['DateTime'] = pd.to_datetime(df['Date'].astype(str) + ' ' + df['Time'].astype(str), 
                                               errors='coerce')
        elif 'Time' in df.columns:
            # Some versions only have Time
            df['DateTime'] = pd.to_datetime(df['Time'], errors='coerce')
        
        # Drop rows where DateTime couldn't be parsed
        df = df.dropna(subset=['DateTime'])
        
        if len(df) == 0:
            print("Warning: No valid timestamps found in CSV")
            return None
        
        # Find power-related columns
        power_columns = [col for col in df.columns if 'Power' in col and '[W]' in col]
        
        if not power_columns:
            print("Warning: No power columns found in {csv_path}")
            print(f"Available columns: {df.columns.tolist()}")
            return None
        
        # Convert power columns to numeric (handles string values)
        for col in power_columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        print(f"Found power columns: {power_columns}")
        
        return df, power_columns
    
    except Exception as e:
        print(f"Error parsing {csv_path}: {e}")
        return None


def load_performance_json(framework, scenario):
    """Load performance JSON data for a framework and scenario."""
    json_path = os.path.join(MEASUREMENTS_DIR, framework, f'{scenario}.json')
    
    if not os.path.exists(json_path):
        print(f"Warning: Performance data not found: {json_path}")
        return []
    
    measurements = []
    with open(json_path, 'r') as f:
        for line in f:
            if line.strip():
                try:
                    measurements.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    
    return measurements


def calculate_energy(df, power_columns, start_time=None, end_time=None):
    """
    Calculate energy consumption from power measurements.
    
    Energy (J) = Average Power (W) × Duration (s)
    """
    if start_time and end_time:
        # Filter to time range
        mask = (df['DateTime'] >= start_time) & (df['DateTime'] <= end_time)
        df_filtered = df[mask]
    else:
        df_filtered = df
    
    if len(df_filtered) == 0:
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
        'power_components': power_stats,
        'num_samples': len(df_filtered)
    }


def analyze_framework_scenario(framework, scenario):
    """Analyze all measurements for a specific framework and scenario."""
    print(f"\n{'='*60}")
    print(f"Analyzing: {framework.upper()} - {scenario.upper()}")
    print('='*60)
    
    # Find all HWiNFO CSV files for this framework and scenario
    pattern = os.path.join(HWINFO_LOGS_DIR, f'{framework}-{scenario}-*.csv')
    csv_files = glob.glob(pattern)
    
    if not csv_files:
        print(f"No HWiNFO logs found matching: {pattern}")
        return None
    
    print(f"Found {len(csv_files)} HWiNFO log files")
    
    # Load performance JSON data
    perf_data = load_performance_json(framework, scenario)
    print(f"Found {len(perf_data)} performance measurements")
    
    results = []
    
    for csv_file in csv_files:
        print(f"\nProcessing: {os.path.basename(csv_file)}")
        
        parsed = parse_hwinfo_csv(csv_file)
        if parsed is None:
            continue
        
        df, power_columns = parsed
        
        # Calculate energy for entire measurement period
        energy_data = calculate_energy(df, power_columns)
        
        if energy_data:
            results.append({
                'file': os.path.basename(csv_file),
                **energy_data
            })
            
            print(f"  Energy: {energy_data['energy_joules']:.2f} J")
            print(f"  Avg Power: {energy_data['avg_power_watts']:.2f} W")
            print(f"  Duration: {energy_data['duration_seconds']:.2f} s")
    
    return results


def generate_summary_report(all_results):
    """Generate summary statistics and comparison report."""
    print("\n" + "="*60)
    print("SUMMARY REPORT")
    print("="*60)
    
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
        print("\n" + df_summary.to_string(index=False))
        
        # Save to CSV
        output_path = os.path.join(OUTPUT_DIR, 'energy_summary.csv')
        df_summary.to_csv(output_path, index=False)
        print(f"\n[OK] Summary saved to: {output_path}")
        
        return df_summary
    else:
        print("No data to summarize")
        return None


def create_comparison_charts(df_summary):
    """Create comparison charts for energy consumption."""
    if df_summary is None or len(df_summary) == 0:
        print("No data available for charts")
        return
    
    print("\n" + "="*60)
    print("GENERATING CHARTS")
    print("="*60)
    
    # Chart 1: Energy consumption by framework and scenario
    fig, ax = plt.subplots(figsize=(14, 6))
    
    scenarios = df_summary['Scenario'].unique()
    frameworks = df_summary['Framework'].unique()
    
    x = np.arange(len(scenarios))
    width = 0.2
    
    for i, framework in enumerate(frameworks):
        data = df_summary[df_summary['Framework'] == framework]
        energies = [data[data['Scenario'] == s]['Avg Energy (J)'].values[0] 
                   if len(data[data['Scenario'] == s]) > 0 else 0 
                   for s in scenarios]
        errors = [data[data['Scenario'] == s]['Std Energy (J)'].values[0] 
                 if len(data[data['Scenario'] == s]) > 0 else 0 
                 for s in scenarios]
        
        ax.bar(x + i*width, energies, width, label=framework, yerr=errors, capsize=5)
    
    ax.set_xlabel('Scenario', fontsize=12, fontweight='bold')
    ax.set_ylabel('Energy Consumption (Joules)', fontsize=12, fontweight='bold')
    ax.set_title('Energy Consumption Comparison by Framework', fontsize=14, fontweight='bold')
    ax.set_xticks(x + width * 1.5)
    ax.set_xticklabels(scenarios)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    chart_path = os.path.join(OUTPUT_DIR, 'energy_comparison.png')
    plt.savefig(chart_path, dpi=300, bbox_inches='tight')
    print(f"[OK] Chart saved: {chart_path}")
    plt.close()
    
    # Chart 2: Average power consumption
    fig, ax = plt.subplots(figsize=(14, 6))
    
    for i, framework in enumerate(frameworks):
        data = df_summary[df_summary['Framework'] == framework]
        powers = [data[data['Scenario'] == s]['Avg Power (W)'].values[0] 
                 if len(data[data['Scenario'] == s]) > 0 else 0 
                 for s in scenarios]
        errors = [data[data['Scenario'] == s]['Std Power (W)'].values[0] 
                 if len(data[data['Scenario'] == s]) > 0 else 0 
                 for s in scenarios]
        
        ax.bar(x + i*width, powers, width, label=framework, yerr=errors, capsize=5)
    
    ax.set_xlabel('Scenario', fontsize=12, fontweight='bold')
    ax.set_ylabel('Average Power (Watts)', fontsize=12, fontweight='bold')
    ax.set_title('Average Power Consumption by Framework', fontsize=14, fontweight='bold')
    ax.set_xticks(x + width * 1.5)
    ax.set_xticklabels(scenarios)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    chart_path = os.path.join(OUTPUT_DIR, 'power_comparison.png')
    plt.savefig(chart_path, dpi=300, bbox_inches='tight')
    print(f"[OK] Chart saved: {chart_path}")
    plt.close()
    
    # Chart 3: Heatmap of energy consumption
    pivot_data = df_summary.pivot(index='Framework', columns='Scenario', values='Avg Energy (J)')
    
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(pivot_data, annot=True, fmt='.1f', cmap='YlOrRd', ax=ax, cbar_kws={'label': 'Energy (J)'})
    ax.set_title('Energy Consumption Heatmap', fontsize=14, fontweight='bold')
    ax.set_xlabel('Scenario', fontsize=12, fontweight='bold')
    ax.set_ylabel('Framework', fontsize=12, fontweight='bold')
    
    plt.tight_layout()
    chart_path = os.path.join(OUTPUT_DIR, 'energy_heatmap.png')
    plt.savefig(chart_path, dpi=300, bbox_inches='tight')
    print(f"[OK] Chart saved: {chart_path}")
    plt.close()


def main():
    """Main analysis function."""
    print("\n" + "="*60)
    print("     HWiNFO ENERGY DATA ANALYZER")
    print("="*60 + "\n")
    
    # Check if HWiNFO logs directory exists
    if not os.path.exists(HWINFO_LOGS_DIR):
        print(f"[ERROR] HWiNFO logs directory not found: {HWINFO_LOGS_DIR}")
        print("\nPlease ensure you have:")
        print("  1. Run measurements with HWiNFO logging")
        print("  2. Saved CSV files to measurements/hwinfo-logs/")
        return
    
    # Find all CSV files
    csv_files = glob.glob(os.path.join(HWINFO_LOGS_DIR, '*.csv'))
    print(f"Found {len(csv_files)} HWiNFO CSV files")
    
    if len(csv_files) == 0:
        print("\n[ERROR] No HWiNFO CSV files found!")
        print(f"Expected location: {HWINFO_LOGS_DIR}")
        return
    
    # Analyze each framework and scenario
    all_results = {}
    
    frameworks = ['react', 'vue', 'svelte', 'angular']
    scenarios = ['simple', 'medium', 'complex']
    
    for framework in frameworks:
        for scenario in scenarios:
            results = analyze_framework_scenario(framework, scenario)
            if results:
                all_results[f"{framework}_{scenario}"] = results
    
    # Generate summary report
    df_summary = generate_summary_report(all_results)
    
    # Create comparison charts
    if df_summary is not None:
        create_comparison_charts(df_summary)
    
    print("\n" + "="*60)
    print("  ANALYSIS COMPLETE!")
    print("="*60 + "\n")
    
    print(f"[OK] Results saved to: {OUTPUT_DIR}/")
    print("   - energy_summary.csv")
    print("   - energy_comparison.png")
    print("   - power_comparison.png")
    print("   - energy_heatmap.png\n")


if __name__ == '__main__':
    main()
