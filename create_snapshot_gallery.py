#!/usr/bin/env python3
"""Create a gallery HTML page showing all snapshots"""

from pathlib import Path
from datetime import datetime
from collections import defaultdict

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
    
    # Group by simulation name
    simulations = defaultdict(dict)
    for png_file in png_files:
        name = png_file.stem
        if '_step50' in name:
            sim_name = name.replace('_step50', '')
            simulations[sim_name]['step50'] = png_file.name
        elif '_step500' in name:
            sim_name = name.replace('_step500', '')
            simulations[sim_name]['step500'] = png_file.name
    
    # Create HTML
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
    
    <div class="gallery">
"""
    
    # Sort simulations by name
    for sim_name in sorted(simulations.keys()):
        sim_data = simulations[sim_name]
        display_name = sim_name.replace('_', ' ').title()
        
        # If we have both step counts, show them together
        if 'step50' in sim_data and 'step500' in sim_data:
            html_content += f"""
        <div class="snapshot-pair">
            <h3>{display_name}</h3>
            <div class="step-label">50 steps:</div>
            <img src="{sim_data['step50']}" alt="{display_name} - 50 steps">
            <div class="step-label">500 steps:</div>
            <img src="{sim_data['step500']}" alt="{display_name} - 500 steps">
        </div>
"""
        # Otherwise show what we have
        elif 'step50' in sim_data:
            html_content += f"""
        <div class="snapshot">
            <img src="{sim_data['step50']}" alt="{display_name}">
            <h3>{display_name}</h3>
            <p class="info">50 steps</p>
        </div>
"""
        elif 'step500' in sim_data:
            html_content += f"""
        <div class="snapshot">
            <img src="{sim_data['step500']}" alt="{display_name}">
            <h3>{display_name}</h3>
            <p class="info">500 steps</p>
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

