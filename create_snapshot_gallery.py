#!/usr/bin/env python3
"""Create a gallery HTML page showing all snapshots"""

from pathlib import Path
from datetime import datetime
from collections import defaultdict
import json

def create_gallery(output_dir: str = 'data/processed/snapshots'):
    """Create HTML gallery of snapshots with side-by-side 50 and 500 step views"""
    snapshots_dir = Path(output_dir)
    
    if not snapshots_dir.exists():
        print(f"Snapshot directory not found: {snapshots_dir}")
        return
    
    # Find all PNG files and group by simulation name
    png_files = sorted(snapshots_dir.glob('*.png'))
    
    if not png_files:
        print("No snapshot images found")
        return
    
    # Group by simulation name and step count
    simulations = defaultdict(dict)
    step_counts = [5, 50, 500, 5000]
    
    for png_file in png_files:
        name = png_file.stem
        for step in step_counts:
            step_str = f'_step{step}'
            if step_str in name:
                sim_name = name.replace(step_str, '')
                simulations[sim_name][f'step{step}'] = png_file.name
                break
    
    # Create HTML
    # Load compression data if available
    compression_data = {}
    compression_file = snapshots_dir / 'compression_analysis.json'
    if compression_file.exists():
        with open(compression_file, 'r') as f:
            comp_results = json.load(f)
            for comp in comp_results:
                key = f"{comp['simulation']}_step{comp['steps']}"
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
            margin-bottom: 8px;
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
    <p class="info">Step counts: {', '.join(map(str, step_counts))}</p>
    
    <div class="gallery">
"""
    
    # Sort simulations by name
    for sim_name in sorted(simulations.keys()):
        sim_data = simulations[sim_name]
        display_name = sim_name.replace('_', ' ').title()
        
        # Show all available step counts
        available_steps = []
        for step in step_counts:
            step_key = f'step{step}'
            if step_key in sim_data:
                available_steps.append((step, sim_data[step_key]))
        
        if available_steps:
            html_content += f"""
        <div class="snapshot-pair">
            <h3>{display_name}</h3>
"""
            for step, filename in available_steps:
                comp_key = f"{sim_name}_step{step}"
                comp_info = ""
                if comp_key in compression_data:
                    comp = compression_data[comp_key]
                    comp_info = f'<div class="compression-info">Compression: {comp["compression_percent"]:.1f}% ({comp["compression_ratio"]:.3f})</div>'
                
                html_content += f"""
            <div class="step-label">{step} steps:</div>
            <img src="{filename}" alt="{display_name} - {step} steps">
            {comp_info}
"""
            html_content += """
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

