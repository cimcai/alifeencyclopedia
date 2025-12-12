#!/usr/bin/env python3
"""Generate visual snapshots of simulation states"""

import sys
sys.path.insert(0, '.')

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.axes_grid1 import make_axes_locatable
from pathlib import Path
from typing import Dict, Any

# Import simulations
from simulations.conway import Conway2D, Conway3D
from simulations.cellular_automata import Rule30, Rule110, LangtonLoops, Wireworld
from simulations.boids import Boids
from simulations.genetic_algorithms import GeneticAlgorithm
from simulations.tierra import Tierra
from simulations.symbiosis import BFFSymbiosis
from simulations.lenia import Lenia
from simulations.stringmol import Stringmol
from simulations.avida import Avida
from simulations.xenobots import Xenobots
from configs.analysis_config import SNAPSHOT_STEP_COUNTS

SIMULATIONS = {
    'conway_2d': (Conway2D, {'width': 100, 'height': 100, 'density': 0.3}),
    'conway_3d': (Conway3D, {'width': 30, 'height': 30, 'depth': 30, 'density': 0.2}),
    'rule30': (Rule30, {'width': 200, 'density': 0.5}),
    'rule110': (Rule110, {'width': 200, 'density': 0.5}),
    'langton_loops': (LangtonLoops, {'width': 100, 'height': 100}),
    'wireworld': (Wireworld, {'width': 100, 'height': 100, 'num_electrons': 5}),
    'boids': (Boids, {'num_boids': 50, 'width': 800, 'height': 600}),
    'genetic_algorithm': (GeneticAlgorithm, {'population_size': 50, 'genome_length': 20}),
    'tierra': (Tierra, {'memory_size': 10000, 'num_creatures': 10}),
    'lenia': (Lenia, {'width': 100, 'height': 100}),
    'stringmol': (Stringmol, {'num_strings': 20, 'max_length': 50}),
    'avida': (Avida, {'memory_size': 10000, 'num_creatures': 10}),
    'xenobots': (Xenobots, {'num_xenobots': 3, 'voxel_size': (8, 8, 7), 'world_size': 100}),
    'bff_brainfuck': (BFFSymbiosis, {'language': 'brainfuck', 'num_programs': 15, 'max_code_length': 50}),
    'bff_forth': (BFFSymbiosis, {'language': 'forth', 'num_programs': 15, 'max_code_length': 50}),
}

def plot_conway_2d(state, ax, title):
    """Plot 2D Conway's Game of Life"""
    ax.imshow(state, cmap='binary', origin='lower', interpolation='nearest')
    ax.set_title(title, fontsize=12)
    ax.axis('off')

def plot_conway_3d(state, ax, title):
    """Plot 3D Conway's Game of Life using 3D voxel visualization"""
    # Get dimensions (state is depth x height x width)
    depth, height, width = state.shape
    
    # Find all live cells
    live_cells = np.where(state == 1)
    num_live = len(live_cells[0])
    
    if num_live > 0:
        # Create voxel array - only show live cells
        # Note: voxels expects (x, y, z) but state is (z, y, x), so we transpose
        voxels = np.zeros((width, height, depth), dtype=bool)
        # Map from (z, y, x) to (x, y, z)
        for z, y, x in zip(live_cells[0], live_cells[1], live_cells[2]):
            voxels[x, y, z] = True
        
        # Plot voxels with nice colors
        ax.voxels(voxels, facecolors='#1f77b4', edgecolors='#000000', alpha=0.9, linewidth=0.1)
    
    # Set labels and title
    ax.set_xlabel('X', fontsize=10)
    ax.set_ylabel('Y', fontsize=10)
    ax.set_zlabel('Z', fontsize=10)
    ax.set_title(f"{title}\nLive cells: {num_live} / {depth * height * width}", fontsize=12)
    
    # Set limits
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.set_zlim(0, depth)
    
    # Set viewing angle for better visualization
    ax.view_init(elev=20, azim=45)

def plot_rule30(state, ax, title):
    """Plot Rule 30 1D CA"""
    # Show as 1D line
    ax.plot(state, 'k-', linewidth=0.5)
    ax.fill_between(range(len(state)), state, alpha=0.3)
    ax.set_title(title, fontsize=12)
    ax.set_xlim(0, len(state))
    ax.set_ylim(-0.1, 1.1)
    ax.axis('off')

def plot_rule110(state, ax, title):
    """Plot Rule 110 1D CA"""
    # Show as 1D line
    ax.plot(state, 'k-', linewidth=0.5)
    ax.fill_between(range(len(state)), state, alpha=0.3)
    ax.set_title(title, fontsize=12)
    ax.set_xlim(0, len(state))
    ax.set_ylim(-0.1, 1.1)
    ax.axis('off')

def plot_langton_loops(state, ax, title):
    """Plot Langton's Loops"""
    cmap = ListedColormap(['black', 'blue', 'green', 'red'])
    ax.imshow(state, cmap=cmap, origin='lower', interpolation='nearest', vmin=0, vmax=3)
    ax.set_title(title, fontsize=12)
    ax.axis('off')

def plot_wireworld(state, ax, title):
    """Plot Wireworld"""
    cmap = ListedColormap(['black', 'yellow', 'red', 'blue'])
    ax.imshow(state, cmap=cmap, origin='lower', interpolation='nearest', vmin=0, vmax=3)
    ax.set_title(title, fontsize=12)
    ax.axis('off')

def plot_boids(state, ax, title):
    """Plot Boids positions"""
    positions = state['positions']
    velocities = state['velocities']
    
    ax.scatter(positions[:, 0], positions[:, 1], s=20, alpha=0.6, c='blue')
    # Draw velocity vectors
    for i in range(min(20, len(positions))):  # Limit to 20 for clarity
        ax.arrow(positions[i, 0], positions[i, 1],
                velocities[i, 0] * 5, velocities[i, 1] * 5,
                head_width=3, head_length=2, fc='red', ec='red', alpha=0.3)
    ax.set_title(title, fontsize=12)
    ax.set_xlim(0, state.get('width', 800))
    ax.set_ylim(0, state.get('height', 600))
    ax.axis('off')

def plot_genetic_algorithm(state, ax, title):
    """Plot Genetic Algorithm population - show genomes as heatmap"""
    population = state['population']
    fitness_scores = state['fitness_scores']
    
    # Show genomes as heatmap
    # Limit to first 50 individuals for readability
    display_pop = population[:50] if len(population) > 50 else population
    display_fitness = fitness_scores[:50] if len(fitness_scores) > 50 else fitness_scores
    
    # Sort by fitness for better visualization (best at top)
    if len(display_pop) > 0:
        sorted_indices = np.argsort(display_fitness)[::-1]
        sorted_pop = display_pop[sorted_indices]
        
        # Create heatmap of genomes
        im = ax.imshow(sorted_pop, aspect='auto', cmap='viridis', interpolation='nearest')
        
        # Color bar
        plt.colorbar(im, ax=ax, label='Gene Value')
    
    ax.set_title(f"{title}\nGen: {state['generation']}, Best: {state['best_fitness']:.3f}, Avg: {state['avg_fitness']:.3f}", fontsize=12)
    ax.set_xlabel('Gene Position')
    ax.set_ylabel('Individual (sorted by fitness)')
    ax.set_yticks([])  # Hide y-axis ticks for cleaner look

def plot_tierra(state, ax, title):
    """Plot Tierra memory state"""
    memory = state['memory']
    # Show memory as 2D visualization
    side = int(np.sqrt(len(memory)))
    if side * side < len(memory):
        side += 1
    
    mem_2d = np.zeros(side * side)
    mem_2d[:len(memory)] = memory
    mem_2d = mem_2d.reshape(side, side)
    
    ax.imshow(mem_2d, cmap='viridis', origin='lower', interpolation='nearest')
    ax.set_title(f"{title}\nCreatures: {state['num_creatures']}", fontsize=12)
    ax.axis('off')

def plot_lenia(state, ax, title):
    """Plot Lenia continuous CA"""
    ax.imshow(state, cmap='viridis', origin='lower', interpolation='bilinear')
    ax.set_title(title, fontsize=12)
    ax.axis('off')

def plot_stringmol(state, ax, title):
    """Plot Stringmol - show actual strings with compact spacing"""
    strings = state['strings']

    # Display strings as text
    ax.axis('off')

    # Show more strings with smaller text and tighter spacing
    display_strings = strings[:40] if len(strings) > 40 else strings

    # Create text display with smaller font and tighter spacing
    y_pos = 0.98
    line_height = 0.022  # Reduced from 0.04 for tighter spacing

    ax.text(0.5, 1.0, f"{title}\n{state['num_strings']} strings, Avg Length: {state['avg_length']:.1f}", 
            ha='center', va='top', fontsize=11, weight='bold', transform=ax.transAxes)

    for i, s in enumerate(display_strings):
        # Truncate long strings for display (can show more chars with smaller font)
        display_str = s if len(s) <= 80 else s[:77] + '...'
        ax.text(0.02, y_pos - i * line_height, f"{i+1:2d}. {display_str}", 
                ha='left', va='top', fontsize=7, family='monospace', transform=ax.transAxes)
    
    if len(strings) > 40:
        ax.text(0.5, y_pos - 40 * line_height, f"... and {len(strings) - 40} more strings", 
                ha='center', va='top', fontsize=7, style='italic', transform=ax.transAxes)

def plot_avida(state, ax, title):
    """Plot Avida memory state"""
    memory = state['memory']
    side = int(np.sqrt(len(memory)))
    if side * side < len(memory):
        side += 1
    
    mem_2d = np.zeros(side * side)
    mem_2d[:len(memory)] = memory
    mem_2d = mem_2d.reshape(side, side)
    
    ax.imshow(mem_2d, cmap='plasma', origin='lower', interpolation='nearest')
    ax.set_title(f"{title}\nCreatures: {state['num_creatures']}, Gen: {state['generation']}", fontsize=12)
    ax.axis('off')

def plot_xenobots(state, ax, title):
    """Plot Xenobots - 3D voxel visualization (projected to 2D)"""
    ax.set_title(title, fontsize=12)
    
    world_size = 100  # Default for voxel-based
    
    # Get actual state from simulation if available
    # For now, show positions and voxel info
    for xenobot_info in state['xenobots']:
        position = xenobot_info.get('position', [0, 0, 0])
        num_muscle = xenobot_info.get('num_muscle_voxels', 0)
        num_passive = xenobot_info.get('num_passive_voxels', 0)
        density = xenobot_info.get('density', 0)
        
        # Draw xenobot as circle, color based on muscle ratio
        muscle_ratio = num_muscle / max(num_muscle + num_passive, 1)
        size = (num_muscle + num_passive) * 0.3
        
        # Project 3D to 2D (x, y)
        circle = plt.Circle((position[0], position[1]), size, 
                          color=plt.cm.RdYlGn(muscle_ratio), 
                          alpha=0.7, edgecolor='black', linewidth=1.5)
        ax.add_patch(circle)
        
        # Label with voxel info
        ax.text(position[0], position[1], f'M:{num_muscle}\nP:{num_passive}', 
               ha='center', va='center', fontsize=7, weight='bold')
    
    ax.set_xlim(0, world_size)
    ax.set_ylim(0, world_size)
    ax.set_aspect('equal')
    ax.axis('off')

def plot_bff(state, ax, title):
    """Plot BFF - show primordial soup visualization with actual characters
    
    Creates a grid visualization where each cell represents a byte value from the programs.
    Programs are arranged in rows, showing the "primordial soup" state.
    Overlays actual characters/bytes as text on the color grid.
    """
    programs = state['programs']
    language = state.get('language', 'unknown')
    num_programs = state.get('num_programs', 0)
    
    # Get all program bytes for primordial soup
    all_bytes = state.get('all_bytes', [])
    
    if not all_bytes or num_programs == 0:
        ax.text(0.5, 0.5, 'No programs', ha='center', va='center', transform=ax.transAxes)
        ax.axis('off')
        return
    
    # Create primordial soup grid
    # Arrange programs side-by-side in rows
    program_length = 64  # Standard BFF program length
    num_programs_to_show = min(num_programs, 50)  # Show fewer programs so text is readable
    
    # Calculate grid dimensions: each row is one program
    rows = num_programs_to_show
    cols = program_length
    
    # Create grid matrix - each row is one program
    grid = np.zeros((rows, cols), dtype=np.uint8)
    
    # Store character representations for each cell
    char_grid = [['' for _ in range(cols)] for _ in range(rows)]
    
    # Fill grid with program bytes (one program per row)
    for i, prog in enumerate(programs[:num_programs_to_show]):
        raw_bytes = prog.get('raw_bytes', [])
        code_raw = prog.get('code_raw', None)  # Get raw code (before formatting)
        
        # Convert raw code to string if needed
        if code_raw is None:
            code_raw = prog.get('code', '')
        
        # Handle different code types
        if isinstance(code_raw, bytes):
            code_str = code_raw.decode('latin-1', errors='replace')  # Preserve all bytes
        elif isinstance(code_raw, str):
            code_str = code_raw
        elif isinstance(code_raw, list):
            code_str = ''.join(str(x) for x in code_raw)
        else:
            code_str = str(code_raw) if code_raw else ''
        
        for j, byte_val in enumerate(raw_bytes[:cols]):
            grid[i, j] = byte_val % 256
            
            # Get character representation
            if j < len(code_str):
                char = code_str[j]
                # Show printable characters, use hex for non-printable
                if 32 <= ord(char) <= 126:  # Printable ASCII
                    char_grid[i][j] = char
                elif char == '\x00':
                    char_grid[i][j] = '·'  # Show dot for null bytes
                else:
                    char_grid[i][j] = f'{byte_val:02x}'  # Hex for non-printable
            else:
                # Fallback: show hex if no string available
                char_grid[i][j] = f'{byte_val:02x}'
    
    # Use a colormap that shows byte values clearly
    # 'viridis' provides good contrast for byte values
    im = ax.imshow(grid, cmap='viridis', aspect='auto', interpolation='nearest', vmin=0, vmax=255)
    
    # Overlay text showing actual characters/bytes
    # Adjust font size based on number of programs and columns
    if rows <= 20 and cols <= 64:
        fontsize = 7
    elif rows <= 30:
        fontsize = 5
    else:
        fontsize = 4
    
    show_text = rows <= 50  # Only show text if not too many rows
    
    if show_text:
        for i in range(rows):
            for j in range(cols):
                char = char_grid[i][j]
                if char:
                    # Choose text color based on background brightness
                    bg_val = grid[i, j]
                    text_color = 'white' if bg_val < 128 else 'black'
                    # Use a subtle background for better readability
                    ax.text(j, i, char, ha='center', va='center', 
                           fontsize=fontsize, color=text_color, weight='bold',
                           family='monospace', 
                           bbox=dict(boxstyle='round,pad=0.1', facecolor='white', alpha=0.3, edgecolor='none'))
    
    # Add title with stats
    ax.set_title(f"{title} ({language})\nPrimordial Soup: {num_programs} programs", 
                fontsize=11, weight='bold', pad=8)
    
    # Set axis labels
    ax.set_xlabel('Byte Position in Program', fontsize=9)
    ax.set_ylabel('Program Index', fontsize=9)
    
    # Add colorbar to show byte value scale
    divider = make_axes_locatable(ax)
    cax = divider.append_axes("right", size="3%", pad=0.05)
    cbar = plt.colorbar(im, cax=cax)
    cbar.set_label('Byte\nValue', rotation=0, labelpad=10, fontsize=8)
    cbar.ax.tick_params(labelsize=7)

def generate_snapshots(steps: int = 50, output_dir: str = 'data/processed/snapshots'):
    """Generate snapshots of all simulations"""
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print("=" * 70)
    print(f"Generating Snapshots (after {steps} steps)")
    print("=" * 70)
    
    plot_functions = {
        'conway_2d': plot_conway_2d,
        'conway_3d': plot_conway_3d,
        'rule30': plot_rule30,
        'rule110': plot_rule110,
        'langton_loops': plot_langton_loops,
        'wireworld': plot_wireworld,
        'boids': plot_boids,
        'genetic_algorithm': plot_genetic_algorithm,
        'tierra': plot_tierra,
        'lenia': plot_lenia,
        'stringmol': plot_stringmol,
        'avida': plot_avida,
        'xenobots': plot_xenobots,
        'bff_brainfuck': plot_bff,
        'bff_forth': plot_bff,
    }
    
    for sim_name, (sim_class, config) in SIMULATIONS.items():
        # Run both mutated and non-mutated versions
        for mutated in [False, True]:
            try:
                mutation_label = "_mutated" if mutated else ""
                print(f"\n[{sim_name}{mutation_label}] Generating snapshot...", end=' ', flush=True)
                
                # Create config with mutation settings
                sim_config = config.copy()
                sim_config['enable_mutations'] = mutated
                sim_config['mutation_rate'] = 0.001  # 0.1% mutation rate
                
                # Run simulation
                sim = sim_class(config=sim_config)
                sim.run(steps=steps, collect_metrics=True)
                state = sim.get_state()
                
                # Get appropriate plot function
                plot_func = plot_functions.get(sim_name, plot_conway_2d)
                
                # Create figure - use 3D projection for Conway 3D
                # Smaller tile size for gallery view
                if sim_name == 'conway_3d':
                    fig = plt.figure(figsize=(6, 6))
                    ax = fig.add_subplot(111, projection='3d')
                else:
                    fig, ax = plt.subplots(figsize=(5, 5))
                
                # Create title with mutation indicator
                title = sim_name.replace('_', ' ').title()
                if mutated:
                    title += " (Mutated)"
                
                # Plot
                if sim_name in ['conway_2d', 'conway_3d', 'langton_loops', 'wireworld', 'lenia']:
                    plot_func(state, ax, title)
                elif sim_name in ['rule30', 'rule110']:
                    plot_func(state, ax, title)
                elif sim_name == 'boids':
                    state_with_size = state.copy()
                    state_with_size['width'] = config.get('width', 800)
                    state_with_size['height'] = config.get('height', 600)
                    plot_func(state_with_size, ax, title)
                else:
                    plot_func(state, ax, title)
                
                # Save
                filename = output_path / f"{sim_name}{mutation_label}_step{steps}.png"
                plt.tight_layout()
                plt.savefig(filename, dpi=150, bbox_inches='tight', facecolor='white')
                plt.close()
                
                print(f"✓ Saved: {filename.name}")
                
            except Exception as e:
                print(f"✗ Error: {e}")
                import traceback
                traceback.print_exc()
    
    print(f"\n{'=' * 70}")
    print(f"Snapshots saved to: {output_path}")
    print(f"{'=' * 70}\n")

def analyze_image_compression(image_path: Path) -> Dict[str, Any]:
    """Analyze image compressibility using gzip compression
    
    Returns compression ratio and metrics
    """
    import gzip
    
    # Read original image
    with open(image_path, 'rb') as f:
        original_data = f.read()
    
    original_size = len(original_data)
    
    # Compress with gzip
    compressed_data = gzip.compress(original_data, compresslevel=9)
    compressed_size = len(compressed_data)
    
    compression_ratio = compressed_size / original_size if original_size > 0 else 0
    compression_percent = (1 - compression_ratio) * 100
    
    return {
        'original_size_bytes': original_size,
        'compressed_size_bytes': compressed_size,
        'compression_ratio': compression_ratio,
        'compression_percent': compression_percent,
        'bytes_saved': original_size - compressed_size
    }


def main():
    """Main function"""
    # Generate snapshots at default step counts
    steps_list = SNAPSHOT_STEP_COUNTS
    
    if len(sys.argv) > 1:
        # If user specifies steps, use that
        try:
            steps_list = [int(sys.argv[1])]
        except ValueError:
            print(f"Invalid step count: {sys.argv[1]}")
            return
    
    compression_results = []
    
    for steps in steps_list:
        print(f"\n{'='*70}")
        print(f"Generating snapshots at {steps} steps")
        print(f"{'='*70}\n")
        generate_snapshots(steps=steps)
        
        # Analyze compression for all generated images
        output_path = Path('data/processed/snapshots')
        for img_file in output_path.glob(f'*_step{steps}.png'):
            comp_data = analyze_image_compression(img_file)
            # Extract simulation name (remove _mutated and _step{steps})
            sim_name = img_file.stem.replace(f'_step{steps}', '').replace('_mutated', '')
            is_mutated = '_mutated' in img_file.stem
            compression_results.append({
                'simulation': sim_name,
                'mutated': is_mutated,
                'steps': steps,
                'filename': img_file.name,
                **comp_data
            })
    
    # Print compression summary
    if compression_results:
        print(f"\n{'='*70}")
        print("Image Compression Analysis")
        print(f"{'='*70}\n")
        print(f"{'Simulation':<25} {'Steps':<8} {'Original':<12} {'Compressed':<12} {'Ratio':<10} {'Saved %':<10}")
        print("-" * 90)
        
        for result in sorted(compression_results, key=lambda x: (x['simulation'], x['steps'])):
            print(f"{result['simulation']:<25} {result['steps']:<8} "
                  f"{result['original_size_bytes']:<12} {result['compressed_size_bytes']:<12} "
                  f"{result['compression_ratio']:<10.4f} {result['compression_percent']:<10.2f}%")
        
        # Save compression data
        import json
        compression_file = output_path / 'compression_analysis.json'
        with open(compression_file, 'w') as f:
            json.dump(compression_results, f, indent=2)
        print(f"\n✓ Compression analysis saved to: {compression_file}")

if __name__ == '__main__':
    main()

