"""
Generate Word Document for Carbon Footprint Analysis
"""

import pandas as pd
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os
from datetime import datetime

# Paths
RESULTS_DIR = os.path.join('..', 'results')
CSV_PATH = os.path.join(RESULTS_DIR, 'carbon_footprint_summary.csv')
OUTPUT_PATH = os.path.join(RESULTS_DIR, 'Carbon_Footprint_Analysis_Report.docx')

def add_heading_with_style(doc, text, level=1):
    """Add a styled heading to the document."""
    heading = doc.add_heading(text, level=level)
    heading.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return heading

def add_table_from_dataframe(doc, df, title=None):
    """Add a table from a pandas DataFrame."""
    if title:
        doc.add_heading(title, level=2)
    
    # Create table
    table = doc.add_table(rows=1, cols=len(df.columns))
    table.style = 'Light Grid Accent 1'
    
    # Add header row
    header_cells = table.rows[0].cells
    for i, column in enumerate(df.columns):
        header_cells[i].text = str(column)
        # Bold header
        for paragraph in header_cells[i].paragraphs:
            for run in paragraph.runs:
                run.font.bold = True
    
    # Add data rows
    for _, row in df.iterrows():
        row_cells = table.add_row().cells
        for i, value in enumerate(row):
            if pd.notna(value):
                if isinstance(value, float):
                    row_cells[i].text = f"{value:.2f}"
                else:
                    row_cells[i].text = str(value)
    
    doc.add_paragraph()  # Add spacing
    return table

def create_carbon_footprint_document():
    """Create comprehensive Word document with carbon footprint analysis."""
    
    print("Loading carbon footprint data...")
    df = pd.read_csv(CSV_PATH)
    
    # Create document
    doc = Document()
    
    # Title
    title = doc.add_heading('Carbon Footprint Analysis Report', level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Subtitle with metadata
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run(f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n').bold = True
    subtitle.add_run('Frontend Framework Energy Consumption Study\n')
    subtitle.add_run('Carbon Intensity: 632 g CO₂/kWh (Bangladesh Grid)')
    
    doc.add_paragraph()  # Spacing
    
    # Executive Summary
    add_heading_with_style(doc, '📊 Executive Summary', level=1)
    
    simple_data = df[df['Scenario'] == 'Simple']
    if len(simple_data) > 0:
        most_efficient = simple_data.loc[simple_data['CO2 per execution (mg)'].idxmin()]
        least_efficient = simple_data.loc[simple_data['CO2 per execution (mg)'].idxmax()]
        
        summary = doc.add_paragraph()
        summary.add_run('Most Efficient Framework (Simple Scenario): ').bold = True
        summary.add_run(f"{most_efficient['Framework']}\n")
        summary.add_run(f"  • CO₂ per execution: {most_efficient['CO2 per execution (mg)']:.2f} mg\n")
        summary.add_run(f"  • Annual CO₂: {most_efficient['Annual CO2 (kg)']:.2f} kg ({most_efficient['Annual CO2 (tons)']:.4f} tons)\n\n")
        
        summary.add_run('Least Efficient Framework (Simple Scenario): ').bold = True
        summary.add_run(f"{least_efficient['Framework']}\n")
        summary.add_run(f"  • CO₂ per execution: {least_efficient['CO2 per execution (mg)']:.2f} mg\n")
        summary.add_run(f"  • Annual CO₂: {least_efficient['Annual CO2 (kg)']:.2f} kg ({least_efficient['Annual CO2 (tons)']:.4f} tons)\n\n")
        
        savings_mg = least_efficient['CO2 per execution (mg)'] - most_efficient['CO2 per execution (mg)']
        savings_annual_kg = least_efficient['Annual CO2 (kg)'] - most_efficient['Annual CO2 (kg)']
        
        summary.add_run('Potential Savings: ').bold = True
        summary.add_run(f"Choosing {most_efficient['Framework']} over {least_efficient['Framework']}\n")
        summary.add_run(f"  • {savings_mg:.2f} mg CO₂ per execution\n")
        summary.add_run(f"  • {savings_annual_kg:.2f} kg CO₂ annually (1M users)\n")
        summary.add_run(f"  • Equivalent to driving {savings_annual_kg * 5:.0f} km less per year\n")
        summary.add_run(f"  • Requires {savings_annual_kg / 22:.1f} trees to offset\n")
    
    doc.add_page_break()
    
    # Complete Data Table
    add_heading_with_style(doc, '📋 Complete Carbon Footprint Data', level=1)
    
    # Select key columns for the main table
    main_columns = ['Framework', 'Scenario', 'Energy (J)', 'CO2 per execution (mg)', 
                    'CO2 per 1M users (kg)', 'Annual CO2 (tons)', 'Equiv: km driven', 'Equiv: trees needed']
    df_main = df[main_columns].copy()
    add_table_from_dataframe(doc, df_main)
    
    doc.add_page_break()
    
    # Rankings by Scenario
    add_heading_with_style(doc, '🏆 Rankings by Scenario', level=1)
    
    for scenario in ['Simple', 'Medium', 'Complex']:
        scenario_data = df[df['Scenario'] == scenario].copy()
        if len(scenario_data) > 0:
            scenario_data = scenario_data.sort_values('CO2 per execution (mg)')
            
            doc.add_heading(f'{scenario} Scenario', level=2)
            
            for idx, (_, row) in enumerate(scenario_data.iterrows(), 1):
                medal = '🥇' if idx == 1 else '🥈' if idx == 2 else '🥉' if idx == 3 else '  '
                p = doc.add_paragraph(style='List Number')
                p.add_run(f"{medal} {row['Framework']}: ").bold = True
                p.add_run(f"{row['CO2 per execution (mg)']:.2f} mg CO₂ per execution")
                if idx == 1:
                    p.add_run(' (Most Efficient)').italic = True
    
    doc.add_page_break()
    
    # Real-World Impact
    add_heading_with_style(doc, '🌍 Real-World Impact (1 Million Users)', level=1)
    
    for scenario in ['Simple', 'Medium', 'Complex']:
        scenario_data = df[df['Scenario'] == scenario]
        if len(scenario_data) > 0:
            doc.add_heading(f'{scenario} Scenario', level=2)
            
            for _, row in scenario_data.iterrows():
                p = doc.add_paragraph()
                p.add_run(f"{row['Framework']}: ").bold = True
                p.add_run(f"\n  • Annual CO₂: {row['Annual CO2 (kg)']:.2f} kg ({row['Annual CO2 (tons)']:.4f} tons)")
                p.add_run(f"\n  • Equivalent to driving {row['Equiv: km driven']:.0f} km")
                p.add_run(f"\n  • Requires {row['Equiv: trees needed']:.1f} trees to offset 🌳\n")
    
    doc.add_page_break()
    
    # Detailed Metrics Table
    add_heading_with_style(doc, '📊 Detailed Metrics', level=1)
    
    detail_columns = ['Framework', 'Scenario', 'CO2 per 1K users (g)', 'CO2 per 10K users (g)', 
                      'CO2 per 100K users (kg)', 'CO2 per 1M users (kg)']
    df_detail = df[detail_columns].copy()
    add_table_from_dataframe(doc, df_detail)
    
    doc.add_page_break()
    
    # Key Findings
    add_heading_with_style(doc, '🎯 Key Findings', level=1)
    
    findings = [
        "Angular is the most energy-efficient framework in Simple and Medium scenarios",
        "React's Simple scenario shows significantly higher emissions (960.82 mg CO₂) - 5.4x higher than Angular",
        "Svelte performs best in the Complex scenario with 208.22 mg CO₂",
        "Angular's Medium scenario has the lowest overall emissions at 138.08 mg CO₂",
        "Choosing the most efficient framework can save up to 285.58 tons of CO₂ annually for 1M users"
    ]
    
    for finding in findings:
        p = doc.add_paragraph(finding, style='List Bullet')
    
    doc.add_paragraph()
    
    # Recommendations
    add_heading_with_style(doc, '💡 Recommendations', level=1)
    
    recommendations = [
        "Choose energy-efficient frameworks for high-traffic applications",
        "Optimize code to reduce execution time and energy consumption",
        "Consider carbon offsets for production applications",
        "Monitor and measure regularly to track improvements",
        "Use renewable energy for hosting when possible",
        "Investigate React's Simple scenario performance anomaly"
    ]
    
    for rec in recommendations:
        p = doc.add_paragraph(rec, style='List Bullet')
    
    doc.add_paragraph()
    
    # Methodology
    add_heading_with_style(doc, '📖 Methodology', level=1)
    
    method = doc.add_paragraph()
    method.add_run('Energy Measurement: ').bold = True
    method.add_run('Energy consumption measured using HWiNFO64 hardware monitoring tool\n\n')
    
    method.add_run('Carbon Calculation: ').bold = True
    method.add_run('CO₂ Emissions (g) = Energy (kWh) × Carbon Intensity (632 g CO₂/kWh)\n\n')
    
    method.add_run('Carbon Intensity: ').bold = True
    method.add_run('Bangladesh electricity grid (632 g CO₂/kWh) based on IEA 2024 data\n\n')
    
    method.add_run('Scaling: ').bold = True
    method.add_run('Results scaled to 1 million users with daily usage assumptions\n\n')
    
    method.add_run('Real-World Equivalents: ').bold = True
    method.add_run('1 kg CO₂ ≈ 5 km driven, 120 smartphone charges, 1 tree absorbs ~22 kg CO₂/year')
    
    # Footer
    doc.add_paragraph()
    footer = doc.add_paragraph()
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer.add_run('\n' + '─' * 60 + '\n').font.color.rgb = RGBColor(128, 128, 128)
    footer.add_run('Frontend Framework Energy Consumption Study\n').italic = True
    footer.add_run(f'Report Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}').font.size = Pt(9)
    
    # Save document
    doc.save(OUTPUT_PATH)
    print(f"\n✅ Word document created successfully!")
    print(f"📄 Saved to: {OUTPUT_PATH}")
    print(f"📊 Total pages: ~{len(doc.sections)} sections")
    
    return OUTPUT_PATH

if __name__ == '__main__':
    print("\n" + "="*60)
    print("  CARBON FOOTPRINT WORD DOCUMENT GENERATOR")
    print("="*60 + "\n")
    
    try:
        output_file = create_carbon_footprint_document()
        print("\n" + "="*60)
        print("  DOCUMENT GENERATION COMPLETE!")
        print("="*60 + "\n")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
