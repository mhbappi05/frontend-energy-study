"""
Generate Carbon Footprint Summary as Word Document
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import pandas as pd
import os
from datetime import datetime

# Paths
RESULTS_DIR = os.path.join('..', 'results')
OUTPUT_FILE = os.path.join(RESULTS_DIR, 'Carbon_Footprint_Analysis.docx')
CSV_FILE = os.path.join(RESULTS_DIR, 'carbon_footprint_summary.csv')

def add_heading_with_color(doc, text, level, color_rgb=(0, 102, 204)):
    """Add a colored heading."""
    heading = doc.add_heading(text, level)
    for run in heading.runs:
        run.font.color.rgb = RGBColor(*color_rgb)
    return heading

def add_table_with_style(doc, data, headers):
    """Add a styled table to the document."""
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = 'Light Grid Accent 1'
    
    # Add headers
    hdr_cells = table.rows[0].cells
    for i, header in enumerate(headers):
        hdr_cells[i].text = header
        # Bold header text
        for paragraph in hdr_cells[i].paragraphs:
            for run in paragraph.runs:
                run.font.bold = True
    
    # Add data rows
    for row_data in data:
        row_cells = table.add_row().cells
        for i, value in enumerate(row_data):
            row_cells[i].text = str(value)
    
    return table

def create_carbon_footprint_doc():
    """Create comprehensive carbon footprint Word document."""
    
    # Load data
    df = pd.read_csv(CSV_FILE)
    
    # Create document
    doc = Document()
    
    # Set document properties
    doc.core_properties.title = 'Carbon Footprint Analysis Report'
    doc.core_properties.author = 'Frontend Energy Study'
    doc.core_properties.subject = 'Framework Carbon Footprint Comparison'
    
    # Title
    title = doc.add_heading('🌍 Carbon Footprint Analysis Report', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Subtitle
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle_run = subtitle.add_run('Frontend Framework Energy & Carbon Emissions Study')
    subtitle_run.font.size = Pt(14)
    subtitle_run.font.color.rgb = RGBColor(100, 100, 100)
    
    # Metadata
    doc.add_paragraph()
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.add_run(f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n').font.size = Pt(10)
    meta.add_run('Region: Bangladesh (632 g CO₂/kWh)\n').font.size = Pt(10)
    meta.add_run('User Scale: 1,000,000 users').font.size = Pt(10)
    
    doc.add_page_break()
    
    # Executive Summary
    add_heading_with_color(doc, '📊 Executive Summary', 1, (0, 102, 204))
    
    # Simple scenario analysis
    simple_data = df[df['Scenario'] == 'Simple'].sort_values('CO2 per execution (mg)')
    
    doc.add_heading('Simple Scenario Rankings', 2)
    
    rankings_data = []
    medals = ['🥇', '🥈', '🥉', '4th']
    for idx, (_, row) in enumerate(simple_data.iterrows()):
        rankings_data.append([
            f"{medals[idx]} {row['Framework']}",
            f"{row['CO2 per execution (mg)']:.2f} mg",
            f"{row['Annual CO2 (kg)']:,.0f} kg",
            f"{row['Equiv: trees needed']:.0f} trees"
        ])
    
    add_table_with_style(doc, rankings_data, 
                        ['Rank', 'CO₂/Execution', 'Annual CO₂', 'Trees Needed'])
    
    # Key findings
    doc.add_paragraph()
    best = simple_data.iloc[0]
    worst = simple_data.iloc[-1]
    
    p = doc.add_paragraph()
    p.add_run('🏆 Winner: ').bold = True
    p.add_run(f"{best['Framework']} with {best['CO2 per execution (mg)']:.2f} mg CO₂ per execution\n")
    
    p = doc.add_paragraph()
    p.add_run('💡 Potential Savings: ').bold = True
    savings = worst['CO2 per execution (mg)'] - best['CO2 per execution (mg)']
    savings_annual = worst['Annual CO2 (kg)'] - best['Annual CO2 (kg)']
    p.add_run(f"Choosing {best['Framework']} over {worst['Framework']} saves:\n")
    p.add_run(f"  • {savings:.2f} mg CO₂ per execution ({(savings/worst['CO2 per execution (mg)']*100):.1f}% reduction)\n")
    p.add_run(f"  • {savings_annual:,.0f} kg CO₂ annually ({savings_annual/1000:.1f} tons)\n")
    p.add_run(f"  • Equivalent to driving {savings_annual*5:,.0f} km less per year\n")
    p.add_run(f"  • Requires {savings_annual/22:.0f} fewer trees to offset")
    
    doc.add_page_break()
    
    # Detailed Results
    add_heading_with_color(doc, '📈 Detailed Results by Scenario', 1, (0, 102, 204))
    
    for scenario in ['Simple', 'Medium', 'Complex']:
        scenario_data = df[df['Scenario'] == scenario].sort_values('CO2 per execution (mg)')
        
        doc.add_heading(f'{scenario} Scenario', 2)
        
        table_data = []
        for idx, (_, row) in enumerate(scenario_data.iterrows()):
            table_data.append([
                f"{idx+1}. {row['Framework']}",
                f"{row['Energy (J)']:.2f} J",
                f"{row['CO2 per execution (mg)']:.2f} mg",
                f"{row['Annual CO2 (kg)']:,.0f} kg",
                f"{row['Equiv: km driven']:,.0f} km",
                f"{row['Equiv: trees needed']:.0f}"
            ])
        
        add_table_with_style(doc, table_data,
                           ['Framework', 'Energy', 'CO₂/Exec', 'Annual CO₂', 'Equiv. Driving', 'Trees'])
        doc.add_paragraph()
    
    doc.add_page_break()
    
    # Real-World Impact
    add_heading_with_color(doc, '🌍 Real-World Impact', 1, (34, 139, 34))
    
    doc.add_heading('Annual Emissions (1 Million Users)', 2)
    
    for scenario in ['Simple', 'Medium', 'Complex']:
        scenario_data = df[df['Scenario'] == scenario]
        
        doc.add_heading(f'{scenario} Scenario', 3)
        
        for _, row in scenario_data.iterrows():
            p = doc.add_paragraph(style='List Bullet')
            p.add_run(f"{row['Framework']}: ").bold = True
            p.add_run(f"{row['Annual CO2 (kg)']:,.0f} kg ({row['Annual CO2 (tons)']:.2f} tons) annually\n")
            p.add_run(f"  → Equivalent to driving {row['Equiv: km driven']:,.0f} km\n")
            p.add_run(f"  → Requires {row['Equiv: trees needed']:.0f} trees to offset\n")
            p.add_run(f"  → {row['Equiv: smartphone charges']:,.0f} smartphone charges")
    
    doc.add_page_break()
    
    # Scaling Projections
    add_heading_with_color(doc, '📊 Scaling Projections', 1, (204, 102, 0))
    
    doc.add_heading('10 Million Users (Annual CO₂)', 2)
    
    scale_10m = []
    for _, row in df[df['Scenario'] == 'Simple'].iterrows():
        scale_10m.append([
            row['Framework'],
            f"{row['Annual CO2 (tons)'] * 10:.1f} tons",
            f"{row['Equiv: km driven'] * 10:,.0f} km",
            f"{row['Equiv: trees needed'] * 10:,.0f} trees"
        ])
    
    add_table_with_style(doc, scale_10m,
                        ['Framework', 'Annual CO₂', 'Equiv. Driving', 'Trees Needed'])
    
    doc.add_paragraph()
    doc.add_heading('100 Million Users (Annual CO₂)', 2)
    
    scale_100m = []
    for _, row in df[df['Scenario'] == 'Simple'].iterrows():
        scale_100m.append([
            row['Framework'],
            f"{row['Annual CO2 (tons)'] * 100:.1f} tons",
            f"{row['Equiv: km driven'] * 100:,.0f} km",
            f"{row['Equiv: trees needed'] * 100:,.0f} trees"
        ])
    
    add_table_with_style(doc, scale_100m,
                        ['Framework', 'Annual CO₂', 'Equiv. Driving', 'Trees Needed'])
    
    doc.add_page_break()
    
    # Recommendations
    add_heading_with_color(doc, '🎯 Recommendations', 1, (139, 0, 139))
    
    recommendations = [
        ('For Simple Applications', 'Choose Svelte or Vue', 
         'Up to 10% CO₂ reduction vs Angular. Best for landing pages, blogs, simple dashboards.'),
        ('For Medium Complexity', 'Choose Svelte or React', 
         'Up to 16% CO₂ reduction vs Angular. Best for e-commerce, SaaS applications, admin panels.'),
        ('For Complex Applications', 'Choose React or Vue', 
         'Up to 8% CO₂ reduction vs Svelte. Best for large-scale enterprise apps, data-heavy applications.'),
    ]
    
    for title, recommendation, description in recommendations:
        doc.add_heading(title, 2)
        p = doc.add_paragraph()
        p.add_run('✅ Recommendation: ').bold = True
        p.add_run(recommendation + '\n')
        p.add_run('📋 Details: ').bold = True
        p.add_run(description)
        doc.add_paragraph()
    
    doc.add_heading('General Best Practices', 2)
    
    best_practices = [
        '🔧 Optimize code to reduce execution time and energy consumption',
        '⚡ Implement lazy loading for components and resources',
        '🌐 Use CDN to reduce server load and improve performance',
        '♻️ Enable caching to minimize repeated operations',
        '🌱 Choose green hosting providers powered by renewable energy',
        '📊 Monitor and measure regularly to track improvements',
        '🎯 Set carbon budget targets for your applications',
        '📚 Educate development team on sustainable coding practices'
    ]
    
    for practice in best_practices:
        doc.add_paragraph(practice, style='List Bullet')
    
    doc.add_page_break()
    
    # Methodology
    add_heading_with_color(doc, '📚 Methodology', 1, (70, 130, 180))
    
    methodology = [
        ('Carbon Intensity', '632 g CO₂/kWh (Bangladesh grid average)'),
        ('Energy Measurement', 'HWiNFO hardware monitoring with real-time power consumption'),
        ('Test Scenarios', 'Simple (100 items), Medium (1,000 items), Complex (5,000 items)'),
        ('User Simulation', 'Human-like behavior with random delays, mouse movements, and scrolling'),
        ('Calculation Method', 'Energy (Joules) → kWh → CO₂ emissions using regional carbon intensity'),
        ('Scaling', 'Linear scaling based on user count and daily usage patterns'),
        ('Equivalents', 'Industry-standard conversion factors for real-world comparisons'),
    ]
    
    for label, value in methodology:
        p = doc.add_paragraph()
        p.add_run(f'{label}: ').bold = True
        p.add_run(value)
    
    doc.add_paragraph()
    
    # Add images if they exist
    doc.add_heading('Visualizations', 2)
    
    images = [
        ('carbon_comparison.png', 'CO₂ Emissions Comparison'),
        ('carbon_annual.png', 'Annual CO₂ Emissions (1M Users)'),
        ('carbon_heatmap.png', 'Carbon Footprint Heatmap')
    ]
    
    for img_file, caption in images:
        img_path = os.path.join(RESULTS_DIR, img_file)
        if os.path.exists(img_path):
            doc.add_paragraph(caption, style='Caption')
            doc.add_picture(img_path, width=Inches(6))
            doc.add_paragraph()
    
    # Footer
    doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run('─' * 50 + '\n\n').font.color.rgb = RGBColor(150, 150, 150)
    footer_run = p.add_run('Frontend Energy Study - Carbon Footprint Analysis\n')
    footer_run.font.size = Pt(10)
    footer_run.font.color.rgb = RGBColor(100, 100, 100)
    footer_run = p.add_run(f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    footer_run.font.size = Pt(9)
    footer_run.font.color.rgb = RGBColor(150, 150, 150)
    
    # Save document
    doc.save(OUTPUT_FILE)
    print(f'[OK] Word document created: {OUTPUT_FILE}')
    print(f'[OK] File size: {os.path.getsize(OUTPUT_FILE) / 1024:.1f} KB')

if __name__ == '__main__':
    print('\n' + '='*60)
    print('  GENERATING CARBON FOOTPRINT WORD DOCUMENT')
    print('='*60 + '\n')
    
    create_carbon_footprint_doc()
    
    print('\n' + '='*60)
    print('  DOCUMENT GENERATION COMPLETE!')
    print('='*60 + '\n')
