#!/usr/bin/env python3
"""Create a gallery HTML page showing all snapshots"""

from pathlib import Path
from datetime import datetime
from collections import defaultdict
import json
import re

def create_gallery(output_dir: str = 'data/processed/snapshots'):
    """Create HTML gallery of snapshots showing all available step counts"""
    snapshots_dir = Path(output_dir)
    
    if not snapshots_dir.exists():
        print(f"Snapshot directory not found: {snapshots_dir}")
        return
    
    # Find all PNG files and group by simulation name
    png_files = sorted(snapshots_dir.glob('*.png'))
    
    if not png_files:
        print("No snapshot images found")
        return
    
    # Group by simulation name, mutation status, and step count
    # Dynamically detect step counts from filenames
    simulations = defaultdict(lambda: defaultdict(dict))
    all_step_counts = set()
    
    # Pattern to match _step{number} or _mutated_step{number} in filename
    step_pattern = re.compile(r'_step(\d+)$')
    mutated_pattern = re.compile(r'_mutated')
    
    for png_file in png_files:
        name = png_file.stem
        # Find step count in filename
        match = step_pattern.search(name)
        if match:
            step = int(match.group(1))
            all_step_counts.add(step)
            # Check if mutated
            is_mutated = bool(mutated_pattern.search(name))
            # Extract base simulation name (remove _mutated and _step{number})
            sim_name = name[:match.start()].replace('_mutated', '')
            mutations_key = 'mutated' if is_mutated else 'normal'
            simulations[sim_name][mutations_key][f'step{step}'] = png_file.name
    
    # Sort step counts
    step_counts = sorted(all_step_counts)
    
    # Create HTML
    # Load compression data if available
    compression_data = {}
    compression_file = snapshots_dir / 'compression_analysis.json'
    if compression_file.exists():
        with open(compression_file, 'r') as f:
            comp_results = json.load(f)
            for comp in comp_results:
                # Handle both mutated and normal versions
                mutation_suffix = "_mutated" if comp.get('mutated', False) else ""
                key = f"{comp['simulation']}{mutation_suffix}_step{comp['steps']}"
                compression_data[key] = comp
    
    html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>Simulation Snapshots Gallery</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 1600px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        h1 {{
            color: #333;
            text-align: center;
        }}
        .gallery {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 15px;
            margin-top: 30px;
        }}
        .snapshot {{
            background: white;
            padding: 10px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .snapshot-pair {{
            background: white;
            padding: 10px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            display: flex;
            flex-direction: column;
        }}
        .snapshot-row {{
            display: flex;
            flex-direction: row;
            flex-wrap: wrap;
            gap: 10px;
            margin-bottom: 10px;
            align-items: flex-start;
        }}
        .snapshot-item {{
            flex: 1;
            display: flex;
            flex-direction: column;
            min-width: 150px;
            max-width: 300px;
        }}
        @media (max-width: 1200px) {{
            .snapshot-item {{
                min-width: 120px;
                max-width: 250px;
            }}
        }}
        .snapshot img {{
            width: 100%;
            height: auto;
            border: 1px solid #ddd;
            border-radius: 4px;
        }}
        .snapshot-pair img {{
            width: 100%;
            height: auto;
            border: 1px solid #ddd;
            border-radius: 4px;
        }}
        .snapshot-item img {{
            width: 100%;
            height: auto;
            border: 1px solid #ddd;
            border-radius: 4px;
        }}
        .snapshot h3, .snapshot-pair h3 {{
            margin-top: 8px;
            margin-bottom: 5px;
            color: #555;
            text-transform: capitalize;
            font-size: 1em;
        }}
        .step-label {{
            font-size: 0.75em;
            color: #888;
            font-weight: bold;
            margin-top: 5px;
            margin-bottom: 3px;
        }}
        .compression-info {{
            font-size: 0.7em;
            color: #999;
            font-style: italic;
            margin-top: 2px;
        }}
        .info {{
            color: #666;
            font-size: 0.8em;
            margin-top: 5px;
        }}
    </style>
</head>
<body>
    <h1>Simulation Snapshots Gallery</h1>
    <p class="info">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    <p class="info">Total simulations: {len(simulations)}</p>
    <p class="info">Step counts found: {', '.join(map(str, step_counts))}</p>
    
    <div class="gallery">
"""
    
    # Sort simulations by name
    for sim_name in sorted(simulations.keys()):
        sim_data = simulations[sim_name]
        display_name = sim_name.replace('_', ' ').title()
        
        # Show all available step counts, with both mutated and normal versions
        for step in step_counts:
            step_key = f'step{step}'
            normal_file = sim_data.get('normal', {}).get(step_key)
            mutated_file = sim_data.get('mutated', {}).get(step_key)
            
            # Only show if at least one version exists
            if normal_file or mutated_file:
                html_content += f"""
        <div class="snapshot-pair">
            <h3>{display_name} - {step} steps</h3>
            <div class="snapshot-row">
"""
                # Show normal version
                if normal_file:
                    comp_key = f"{sim_name}_step{step}"
                    comp_info = ""
                    if comp_key in compression_data:
                        comp = compression_data[comp_key]
                        if not comp.get('mutated', False):
                            comp_info = f'<div class="compression-info">Compression: {comp["compression_percent"]:.1f}% ({comp["compression_ratio"]:.3f})</div>'
                    
                    html_content += f"""
                <div class="snapshot-item">
                    <div class="step-label">Normal:</div>
                    <img src="{normal_file}" alt="{display_name} - Normal - {step} steps">
                    {comp_info}
                </div>
"""
                
                # Show mutated version
                if mutated_file:
                    comp_key = f"{sim_name}_mutated_step{step}"
                    comp_info = ""
                    if comp_key in compression_data:
                        comp = compression_data[comp_key]
                        if comp.get('mutated', False):
                            comp_info = f'<div class="compression-info">Compression: {comp["compression_percent"]:.1f}% ({comp["compression_ratio"]:.3f})</div>'
                    
                    html_content += f"""
                <div class="snapshot-item">
                    <div class="step-label">Mutated:</div>
                    <img src="{mutated_file}" alt="{display_name} - Mutated - {step} steps">
                    {comp_info}
                </div>
"""
                
                html_content += """
            </div>
        </div>
"""
    
    html_content += """
    </div>
</body>
</html>
"""
    
    # Save HTML
    gallery_file = snapshots_dir / 'gallery.html'
    with open(gallery_file, 'w') as f:
        f.write(html_content)
    
    print(f"Gallery created: {gallery_file}")
    print(f"Open in browser: file://{gallery_file.absolute()}")
    return gallery_file

if __name__ == '__main__':
    create_gallery()

