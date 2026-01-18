"""
Carbon Footprint Calculator for Frontend Frameworks

This script calculates CO₂ emissions from energy measurements collected
via HWiNFO and performance data.

Usage:
    python calculate-carbon-footprint.py
    python calculate-carbon-footprint.py --carbon-intensity 632
    python calculate-carbon-footprint.py --region bangladesh
    python calculate-carbon-footprint.py --users 1000000
"""

import pandas as pd
import numpy as np
import json
import os
import sys
import glob
import argparse
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime

# Configuration
MEASUREMENTS_DIR = os.path.join('..', 'measurements')
HWINFO_LOGS_DIR = os.path.join(MEASUREMENTS_DIR, 'hwinfo-logs')
OUTPUT_DIR = os.path.join('..', 'results')

# Ensure output directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Carbon intensity by region (g CO₂/kWh)
CARBON_INTENSITIES = {
    'global': 475,
    'bangladesh': 632,
    'india': 708,
    'china': 555,
    'usa': 386,
    'eu': 275,
    'germany': 348,
    'france': 52,
    'uk': 233,
    'norway': 18,
    'iceland': 12,
    'australia': 510,
    'japan': 462,
    'canada': 120,
    'brazil': 82
}

# Conversion constants
JOULES_TO_KWH = 3_600_000  # 1 kWh = 3,600,000 Joules
GRAMS_TO_KG = 1000
GRAMS_TO_TONS = 1_000_000

# Set plotting style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (14, 8)


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Calculate carbon footprint from energy measurements'
    )
    parser.add_argument(
        '--carbon-intensity',
        type=float,
        help='Carbon intensity in g CO₂/kWh (overrides region)'
    )
    parser.add_argument(
        '--region',
        type=str,
        choices=list(CARBON_INTENSITIES.keys()),
        default='bangladesh',
        help='Region for carbon intensity lookup'
    )
    parser.add_argument(
        '--users',
        type=int,
        default=1_000_000,
        help='Number of users for scaling calculations'
    )
    parser.add_argument(
        '--export',
        type=str,
        choices=['csv', 'excel', 'both'],
        default='csv',
        help='Export format for results'
    )
    
    return parser.parse_args()


def load_energy_summary():
    """Load energy summary from previous analysis."""
    summary_path = os.path.join(OUTPUT_DIR, 'energy_summary.csv')
    
    if not os.path.exists(summary_path):
        print(f"❌ Energy summary not found: {summary_path}")
        print("\nPlease run energy analysis first:")
        print("  python analyze-hwinfo.py")
        return None
    
    df = pd.read_csv(summary_path)
    print(f"[OK] Loaded energy data: {len(df)} measurements")
    return df


def calculate_carbon_footprint(energy_joules, carbon_intensity):
    """
    Calculate CO₂ emissions from energy consumption.
    
    Args:
        energy_joules: Energy in Joules
        carbon_intensity: Carbon intensity in g CO₂/kWh
    
    Returns:
        dict with CO₂ emissions in various units
    """
    # Convert Joules to kWh
    energy_kwh = energy_joules / JOULES_TO_KWH
    
    # Calculate CO₂ in grams
    co2_grams = energy_kwh * carbon_intensity
    
    return {
        'energy_joules': energy_joules,
        'energy_kwh': energy_kwh,
        'co2_milligrams': co2_grams * 1000,
        'co2_grams': co2_grams,
        'co2_kilograms': co2_grams / GRAMS_TO_KG,
        'co2_tons': co2_grams / GRAMS_TO_TONS
    }


def scale_emissions(co2_per_execution, num_users, executions_per_user_per_day=1):
    """
    Scale emissions to different user counts and time periods.
    
    Args:
        co2_per_execution: CO₂ in grams per single execution
        num_users: Number of users
        executions_per_user_per_day: How many times each user runs the app per day
    
    Returns:
        dict with scaled emissions
    """
    daily_total = co2_per_execution * num_users * executions_per_user_per_day
    
    return {
        'per_execution_mg': co2_per_execution * 1000,
        'per_1k_users_g': co2_per_execution * 1_000,
        'per_10k_users_g': co2_per_execution * 10_000,
        'per_100k_users_kg': (co2_per_execution * 100_000) / GRAMS_TO_KG,
        'per_1m_users_kg': (co2_per_execution * 1_000_000) / GRAMS_TO_KG,
        'daily_total_kg': daily_total / GRAMS_TO_KG,
        'weekly_total_kg': (daily_total * 7) / GRAMS_TO_KG,
        'monthly_total_kg': (daily_total * 30) / GRAMS_TO_KG,
        'annual_total_kg': (daily_total * 365) / GRAMS_TO_KG,
        'annual_total_tons': (daily_total * 365) / GRAMS_TO_TONS
    }


def get_real_world_equivalents(co2_kg):
    """
    Convert CO₂ emissions to real-world equivalents.
    
    Args:
        co2_kg: CO₂ in kilograms
    
    Returns:
        dict with various equivalents
    """
    return {
        'km_driven': co2_kg * 5,  # 1 kg CO₂ ≈ 5 km driven
        'smartphone_charges': co2_kg * 120,  # 1 kg CO₂ ≈ 120 charges
        'trees_needed': co2_kg / 22,  # 1 tree absorbs ~22 kg CO₂/year
        'light_bulb_hours': co2_kg * 17,  # 1 kg CO₂ ≈ 17 hours of 60W bulb
        'flights_nyc_london': co2_kg / 1000  # ~1 ton CO₂ per round trip
    }


def analyze_carbon_footprint(df_energy, carbon_intensity, num_users):
    """Analyze carbon footprint for all frameworks and scenarios."""
    print(f"\n{'='*60}")
    print(f"CARBON FOOTPRINT ANALYSIS")
    print(f"{'='*60}")
    print(f"Carbon Intensity: {carbon_intensity} g CO2/kWh")
    print(f"User Scale: {num_users:,} users")
    print('='*60)
    
    results = []
    
    for _, row in df_energy.iterrows():
        framework = row['Framework']
        scenario = row['Scenario']
        avg_energy_j = row['Avg Energy (J)']
        
        # Calculate carbon footprint
        carbon = calculate_carbon_footprint(avg_energy_j, carbon_intensity)
        
        # Scale to user counts
        scaled = scale_emissions(carbon['co2_grams'], num_users)
        
        # Get real-world equivalents (annual for 1M users)
        equivalents = get_real_world_equivalents(scaled['annual_total_kg'])
        
        results.append({
            'Framework': framework,
            'Scenario': scenario,
            'Energy (J)': avg_energy_j,
            'Energy (kWh)': carbon['energy_kwh'],
            'CO2 per execution (mg)': carbon['co2_milligrams'],
            'CO2 per execution (g)': carbon['co2_grams'],
            'CO2 per 1K users (g)': scaled['per_1k_users_g'],
            'CO2 per 10K users (g)': scaled['per_10k_users_g'],
            'CO2 per 100K users (kg)': scaled['per_100k_users_kg'],
            'CO2 per 1M users (kg)': scaled['per_1m_users_kg'],
            'Annual CO2 (kg)': scaled['annual_total_kg'],
            'Annual CO2 (tons)': scaled['annual_total_tons'],
            'Equiv: km driven': equivalents['km_driven'],
            'Equiv: trees needed': equivalents['trees_needed'],
            'Equiv: smartphone charges': equivalents['smartphone_charges']
        })
    
    df_carbon = pd.DataFrame(results)
    return df_carbon


def generate_carbon_report(df_carbon, carbon_intensity, region, num_users):
    """Generate detailed carbon footprint report."""
    report_path = os.path.join(OUTPUT_DIR, 'carbon_footprint_report.md')
    
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(f"# Carbon Footprint Analysis Report\n\n")
        f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"**Carbon Intensity:** {carbon_intensity} g CO₂/kWh ({region.upper()})\n\n")
        f.write(f"**User Scale:** {num_users:,} users\n\n")
        f.write("---\n\n")
        
        f.write("## Executive Summary\n\n")
        
        # Find most and least efficient
        simple_data = df_carbon[df_carbon['Scenario'] == 'Simple']
        if len(simple_data) > 0:
            most_efficient = simple_data.loc[simple_data['CO2 per execution (mg)'].idxmin()]
            least_efficient = simple_data.loc[simple_data['CO2 per execution (mg)'].idxmax()]
            
            f.write(f"### Simple Scenario Results\n\n")
            f.write(f"**Most Efficient:** {most_efficient['Framework']}\n")
            f.write(f"- {most_efficient['CO2 per execution (mg)']:.2f} mg CO2 per execution\n")
            f.write(f"- {most_efficient['Annual CO2 (kg)']:.2f} kg CO2 annually ({num_users:,} users)\n\n")
            
            f.write(f"**Least Efficient:** {least_efficient['Framework']}\n")
            f.write(f"- {least_efficient['CO2 per execution (mg)']:.2f} mg CO2 per execution\n")
            f.write(f"- {least_efficient['Annual CO2 (kg)']:.2f} kg CO2 annually ({num_users:,} users)\n\n")
            
            savings_mg = least_efficient['CO2 per execution (mg)'] - most_efficient['CO2 per execution (mg)']
            savings_annual_kg = least_efficient['Annual CO2 (kg)'] - most_efficient['Annual CO2 (kg)']
            
            f.write(f"**Potential Savings:** Choosing {most_efficient['Framework']} over {least_efficient['Framework']}\n")
            f.write(f"- {savings_mg:.2f} mg CO2 per execution\n")
            f.write(f"- {savings_annual_kg:.2f} kg CO2 annually\n")
            f.write(f"- Equivalent to driving {savings_annual_kg * 5:.0f} km less per year\n")
            f.write(f"- Requires {savings_annual_kg / 22:.1f} trees to offset\n\n")
        
        f.write("---\n\n")
        f.write("## Detailed Results\n\n")
        f.write(df_carbon.to_markdown(index=False, floatfmt='.2f'))
        f.write("\n\n---\n\n")
        
        f.write("## Real-World Impact\n\n")
        f.write("### Annual Emissions (1 Million Users)\n\n")
        
        for scenario in ['Simple', 'Medium', 'Complex']:
            scenario_data = df_carbon[df_carbon['Scenario'] == scenario]
            if len(scenario_data) > 0:
                f.write(f"#### {scenario} Scenario\n\n")
                for _, row in scenario_data.iterrows():
                    f.write(f"**{row['Framework']}:**\n")
                    f.write(f"- Annual CO2: {row['Annual CO2 (kg)']:.2f} kg ({row['Annual CO2 (tons)']:.4f} tons)\n")
                    f.write(f"- Equivalent to driving {row['Equiv: km driven']:.0f} km\n")
                    f.write(f"- Requires {row['Equiv: trees needed']:.1f} trees to offset\n\n")
        
        f.write("---\n\n")
        f.write("## Recommendations\n\n")
        f.write("1. **Choose energy-efficient frameworks** for high-traffic applications\n")
        f.write("2. **Optimize code** to reduce execution time and energy consumption\n")
        f.write("3. **Consider carbon offsets** for production applications\n")
        f.write("4. **Monitor and measure** regularly to track improvements\n")
        f.write("5. **Use renewable energy** for hosting when possible\n\n")
    
    print(f"[OK] Report generated: {report_path}")


def create_carbon_charts(df_carbon):
    """Create visualization charts for carbon footprint."""
    print(f"\n{'='*60}")
    print("GENERATING CARBON FOOTPRINT CHARTS")
    print('='*60)
    
    # Chart 1: CO2 emissions by framework and scenario
    fig, ax = plt.subplots(figsize=(14, 8))
    
    scenarios = df_carbon['Scenario'].unique()
    frameworks = df_carbon['Framework'].unique()
    
    x = np.arange(len(scenarios))
    width = 0.2
    
    for i, framework in enumerate(frameworks):
        data = df_carbon[df_carbon['Framework'] == framework]
        emissions = [data[data['Scenario'] == s]['CO2 per execution (mg)'].values[0] 
                    if len(data[data['Scenario'] == s]) > 0 else 0 
                    for s in scenarios]
        
        ax.bar(x + i*width, emissions, width, label=framework)
    
    ax.set_xlabel('Scenario', fontsize=12, fontweight='bold')
    ax.set_ylabel('CO2 Emissions (milligrams)', fontsize=12, fontweight='bold')
    ax.set_title('Carbon Footprint Comparison by Framework', fontsize=14, fontweight='bold')
    ax.set_xticks(x + width * 1.5)
    ax.set_xticklabels(scenarios)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    chart_path = os.path.join(OUTPUT_DIR, 'carbon_comparison.png')
    plt.savefig(chart_path, dpi=300, bbox_inches='tight')
    print(f"[OK] Chart saved: {chart_path}")
    plt.close()
    
    # Chart 2: Annual CO2 emissions (1M users)
    fig, ax = plt.subplots(figsize=(14, 8))
    
    for i, framework in enumerate(frameworks):
        data = df_carbon[df_carbon['Framework'] == framework]
        emissions = [data[data['Scenario'] == s]['Annual CO2 (kg)'].values[0] 
                    if len(data[data['Scenario'] == s]) > 0 else 0 
                    for s in scenarios]
        
        ax.bar(x + i*width, emissions, width, label=framework)
    
    ax.set_xlabel('Scenario', fontsize=12, fontweight='bold')
    ax.set_ylabel('Annual CO2 Emissions (kg)', fontsize=12, fontweight='bold')
    ax.set_title('Annual Carbon Footprint (1 Million Users)', fontsize=14, fontweight='bold')
    ax.set_xticks(x + width * 1.5)
    ax.set_xticklabels(scenarios)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    chart_path = os.path.join(OUTPUT_DIR, 'carbon_annual.png')
    plt.savefig(chart_path, dpi=300, bbox_inches='tight')
    print(f"[OK] Chart saved: {chart_path}")
    plt.close()
    
    # Chart 3: Heatmap of CO2 emissions
    pivot_data = df_carbon.pivot(index='Framework', columns='Scenario', values='CO2 per execution (mg)')
    
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(pivot_data, annot=True, fmt='.2f', cmap='YlOrRd', ax=ax, 
                cbar_kws={'label': 'CO2 (mg)'})
    ax.set_title('Carbon Footprint Heatmap (mg CO2 per execution)', fontsize=14, fontweight='bold')
    ax.set_xlabel('Scenario', fontsize=12, fontweight='bold')
    ax.set_ylabel('Framework', fontsize=12, fontweight='bold')
    
    plt.tight_layout()
    chart_path = os.path.join(OUTPUT_DIR, 'carbon_heatmap.png')
    plt.savefig(chart_path, dpi=300, bbox_inches='tight')
    print(f"[OK] Chart saved: {chart_path}")
    plt.close()


def main():
    """Main function."""
    args = parse_arguments()
    
    print("\n" + "="*60)
    print("     CARBON FOOTPRINT CALCULATOR")
    print("="*60 + "\n")
    
    # Determine carbon intensity
    if args.carbon_intensity:
        carbon_intensity = args.carbon_intensity
        region = 'custom'
    else:
        carbon_intensity = CARBON_INTENSITIES[args.region]
        region = args.region
    
    print(f"Region: {region.upper()}")
    print(f"Carbon Intensity: {carbon_intensity} g CO2/kWh")
    print(f"User Scale: {args.users:,} users\n")
    
    # Load energy summary
    df_energy = load_energy_summary()
    if df_energy is None:
        return
    
    # Calculate carbon footprint
    df_carbon = analyze_carbon_footprint(df_energy, carbon_intensity, args.users)
    
    # Save results
    output_path = os.path.join(OUTPUT_DIR, 'carbon_footprint_summary.csv')
    df_carbon.to_csv(output_path, index=False)
    print(f"\n[OK] Carbon footprint summary saved: {output_path}")
    
    if args.export in ['excel', 'both']:
        excel_path = os.path.join(OUTPUT_DIR, 'carbon_footprint_summary.xlsx')
        df_carbon.to_excel(excel_path, index=False)
        print(f"[OK] Excel file saved: {excel_path}")
    
    # Generate report
    generate_carbon_report(df_carbon, carbon_intensity, region, args.users)
    
    # Create charts
    create_carbon_charts(df_carbon)
    
    print("\n" + "="*60)
    print("  CARBON FOOTPRINT ANALYSIS COMPLETE!")
    print("="*60 + "\n")
    
    print(f"[OK] Results saved to: {OUTPUT_DIR}/")
    print("   - carbon_footprint_summary.csv")
    print("   - carbon_footprint_report.md")
    print("   - carbon_comparison.png")
    print("   - carbon_annual.png")
    print("   - carbon_heatmap.png\n")
    
    # Print summary
    print("[SUMMARY] Quick Summary:\n")
    simple_data = df_carbon[df_carbon['Scenario'] == 'Simple']
    if len(simple_data) > 0:
        print("Simple Scenario (per execution):")
        for _, row in simple_data.iterrows():
            print(f"  {row['Framework']:8s}: {row['CO2 per execution (mg)']:6.2f} mg CO2")
        print()


if __name__ == '__main__':
    main()

