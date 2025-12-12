#!/usr/bin/env python3
"""Generate visual snapshots of simulation states"""

import sys
sys.path.insert(0, '.')

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from pathlib import Path
from typing import Dict, Any

# Import simulations
from simulations.conway import Conway2D, Conway3D
from simulations.cellular_automata import Rule110, LangtonLoops, Wireworld
from simulations.boids import Boids
from simulations.genetic_algorithms import GeneticAlgorithm
from simulations.tierra import Tierra
from simulations.symbiosis import BFFSymbiosis
from simulations.lenia import Lenia
from simulations.stringmol import Stringmol
from simulations.avida import Avida
from simulations.xenobots import Xenobots

SIMULATIONS = {
    'conway_2d': (Conway2D, {'width': 100, 'height': 100, 'density': 0.3}),
    'conway_3d': (Conway3D, {'width': 30, 'height': 30, 'depth': 30, 'density': 0.2}),
    'rule110': (Rule110, {'width': 200, 'density': 0.5}),
    'langton_loops': (LangtonLoops, {'width': 100, 'height': 100}),
    'wireworld': (Wireworld, {'width': 100, 'height': 100, 'num_electrons': 5}),
    'boids': (Boids, {'num_boids': 50, 'width': 800, 'height': 600}),
    'genetic_algorithm': (GeneticAlgorithm, {'population_size': 50, 'genome_length': 20}),
    'tierra': (Tierra, {'memory_size': 10000, 'num_creatures': 10}),
    'lenia': (Lenia, {'width': 100, 'height': 100}),
    'stringmol': (Stringmol, {'num_strings': 20, 'max_length': 50}),
    'avida': (Avida, {'memory_size': 10000, 'num_creatures': 10}),
    'xenobots': (Xenobots, {'num_xenobots': 5, 'cells_per_xenobot': 100, 'world_size': 500}),
    'bff_brainfuck': (BFFSymbiosis, {'language': 'brainfuck', 'num_programs': 15, 'max_code_length': 50}),
    'bff_forth': (BFFSymbiosis, {'language': 'forth', 'num_programs': 15, 'max_code_length': 50}),
}

def plot_conway_2d(state, ax, title):
    """Plot 2D Conway's Game of Life"""
    ax.imshow(state, cmap='binary', origin='lower', interpolation='nearest')
    ax.set_title(title, fontsize=12)
    ax.axis('off')

def plot_conway_3d(state, ax, title):
    """Plot 3D Conway's Game of Life (2D slice)"""
    # Show middle slice
    mid_slice = state[state.shape[0] // 2, :, :]
    ax.imshow(mid_slice, cmap='binary', origin='lower', interpolation='nearest')
    ax.set_title(f"{title} (middle slice)", fontsize=12)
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
    """Plot Genetic Algorithm population"""
    population = state['population']
    fitness_scores = state['fitness_scores']
    
    # Show fitness distribution
    ax.hist(fitness_scores, bins=20, color='green', alpha=0.7, edgecolor='black')
    ax.set_title(f"{title}\nBest: {state['best_fitness']:.3f}, Avg: {state['avg_fitness']:.3f}", fontsize=12)
    ax.set_xlabel('Fitness')
    ax.set_ylabel('Count')
    ax.grid(True, alpha=0.3)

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
    """Plot Stringmol string lengths"""
    strings = state['strings']
    lengths = [len(s) for s in strings]
    
    ax.hist(lengths, bins=20, color='purple', alpha=0.7, edgecolor='black')
    ax.set_title(f"{title}\nStrings: {state['num_strings']}, Avg Length: {state['avg_length']:.1f}", fontsize=12)
    ax.set_xlabel('String Length')
    ax.set_ylabel('Count')
    ax.grid(True, alpha=0.3)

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
    """Plot Xenobots positions"""
    ax.set_title(title, fontsize=12)
    
    # Get world size from first xenobot if available
    world_size = 500
    
    for xenobot_info in state['xenobots']:
        center = xenobot_info.get('center', [0, 0])
        num_cells = xenobot_info.get('num_cells', 0)
        ciliated_ratio = xenobot_info.get('ciliated_ratio', 0)
        
        # Draw xenobot as circle
        circle = plt.Circle(center, num_cells * 0.5, 
                          color=plt.cm.RdYlGn(ciliated_ratio), 
                          alpha=0.6, edgecolor='black', linewidth=1)
        ax.add_patch(circle)
    
    ax.set_xlim(0, world_size)
    ax.set_ylim(0, world_size)
    ax.set_aspect('equal')
    ax.axis('off')

def plot_bff(state, ax, title):
    """Plot BFF program states"""
    programs = state['programs']
    
    # Show code length distribution
    code_lengths = [p['code_length'] for p in programs]
    fitnesses = [p['fitness'] for p in programs]
    
    ax.scatter(code_lengths, fitnesses, alpha=0.6, s=50, c='orange')
    ax.set_title(f"{title}\nPrograms: {state['num_programs']}, Partnerships: {state['num_partnerships']}", fontsize=12)
    ax.set_xlabel('Code Length')
    ax.set_ylabel('Fitness')
    ax.grid(True, alpha=0.3)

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
        try:
            print(f"\n[{sim_name}] Generating snapshot...", end=' ', flush=True)
            
            # Run simulation
            sim = sim_class(config=config)
            sim.run(steps=steps, collect_metrics=True)
            state = sim.get_state()
            
            # Create figure
            fig, ax = plt.subplots(figsize=(8, 8))
            
            # Get appropriate plot function
            plot_func = plot_functions.get(sim_name, plot_conway_2d)
            
            # Plot
            if sim_name in ['conway_2d', 'conway_3d', 'langton_loops', 'wireworld', 'lenia']:
                plot_func(state, ax, sim_name.replace('_', ' ').title())
            elif sim_name == 'rule110':
                plot_func(state, ax, sim_name.replace('_', ' ').title())
            elif sim_name == 'boids':
                state_with_size = state.copy()
                state_with_size['width'] = config.get('width', 800)
                state_with_size['height'] = config.get('height', 600)
                plot_func(state_with_size, ax, sim_name.replace('_', ' ').title())
            else:
                plot_func(state, ax, sim_name.replace('_', ' ').title())
            
            # Save
            filename = output_path / f"{sim_name}_step{steps}.png"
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

def main():
    """Main function"""
    steps = 50
    if len(sys.argv) > 1:
        steps = int(sys.argv[1])
    
    generate_snapshots(steps=steps)

if __name__ == '__main__':
    main()

