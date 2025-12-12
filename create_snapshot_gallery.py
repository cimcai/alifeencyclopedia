#!/usr/bin/env python3
"""Create a gallery HTML page showing all snapshots"""

from pathlib import Path
from datetime import datetime

def create_gallery(output_dir: str = 'data/processed/snapshots'):
    """Create HTML gallery of snapshots"""
    snapshots_dir = Path(output_dir)
    
    if not snapshots_dir.exists():
        print(f"Snapshot directory not found: {snapshots_dir}")
        return
    
    # Find all PNG files
    png_files = sorted(snapshots_dir.glob('*.png'))
    
    if not png_files:
        print("No snapshot images found")
        return
    
    # Create HTML
    html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>Simulation Snapshots Gallery</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            max-width: 1200px;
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
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 20px;
            margin-top: 30px;
        }}
        .snapshot {{
            background: white;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .snapshot img {{
            width: 100%;
            height: auto;
            border: 1px solid #ddd;
            border-radius: 4px;
        }}
        .snapshot h3 {{
            margin-top: 10px;
            color: #555;
            text-transform: capitalize;
        }}
        .info {{
            color: #666;
            font-size: 0.9em;
            margin-top: 5px;
        }}
    </style>
</head>
<body>
    <h1>Simulation Snapshots Gallery</h1>
    <p class="info">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    <p class="info">Total snapshots: {len(png_files)}</p>
    
    <div class="gallery">
"""
    
    for png_file in png_files:
        sim_name = png_file.stem.replace('_step50', '').replace('_', ' ').title()
        html_content += f"""
        <div class="snapshot">
            <img src="{png_file.name}" alt="{sim_name}">
            <h3>{sim_name}</h3>
            <p class="info">File: {png_file.name}</p>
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

