#!/usr/bin/env python3
"""Analyze the effects of mutations on simulation metrics

Compares Shannon entropy, high-order entropy, computational cost, and other metrics
between mutated and non-mutated versions of all simulations.
"""

import sys
sys.path.insert(0, '.')

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Tuple
from collections import defaultdict

# Set style - use greenscale as requested
plt.style.use('default')
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.grid'] = True
plt.rcParams['grid.alpha'] = 0.3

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
from configs.analysis_config import DEFAULT_STEP_COUNTS

SIMULATIONS = {
    'conway_2d': (Conway2D, {'width': 50, 'height': 50, 'density': 0.3}),
    'conway_3d': (Conway3D, {'width': 20, 'height': 20, 'depth': 20, 'density': 0.2}),
    'rule30': (Rule30, {'width': 100, 'density': 0.5}),
    'rule110': (Rule110, {'width': 100, 'density': 0.5}),
    'langton_loops': (LangtonLoops, {'width': 50, 'height': 50}),
    'wireworld': (Wireworld, {'width': 50, 'height': 50, 'num_electrons': 5}),
    'boids': (Boids, {'num_boids': 50, 'width': 800, 'height': 600}),
    'genetic_algorithm': (GeneticAlgorithm, {'population_size': 30, 'genome_length': 15}),
    'tierra': (Tierra, {'memory_size': 5000, 'num_creatures': 5}),
    'lenia': (Lenia, {'width': 50, 'height': 50}),
    'stringmol': (Stringmol, {'num_strings': 15, 'max_length': 30}),
    'avida': (Avida, {'memory_size': 5000, 'num_creatures': 5}),
    'xenobots': (Xenobots, {'num_xenobots': 3, 'voxel_size': (8, 8, 7), 'world_size': 100}),
    'bff_brainfuck': (BFFSymbiosis, {'language': 'brainfuck', 'num_programs': 10, 'program_length': 50}),
    'bff_forth': (BFFSymbiosis, {'language': 'forth', 'num_programs': 10, 'program_length': 50}),
}

STEP_COUNTS = DEFAULT_STEP_COUNTS
MUTATION_RATE = 0.001  # 0.1% mutation rate


def run_simulation_with_mutations(sim_name: str, sim_class, config: Dict[str, Any], 
                                   steps: int, mutated: bool) -> Dict[str, Any]:
    """Run simulation with or without mutations and collect metrics"""
    try:
        # Create config with mutation settings
        sim_config = config.copy()
        sim_config['enable_mutations'] = mutated
        sim_config['mutation_rate'] = MUTATION_RATE
        
        sim = sim_class(config=sim_config)
        sim.run(steps=steps, collect_metrics=True)
        
        metrics_summary = sim.get_metrics_summary()
        entropy_metrics = sim.metrics['entropy']
        computational_metrics = sim.metrics['computational']
        
        return {
            'simulation': sim_name,
            'mutated': mutated,
            'steps': steps,
            'summary': metrics_summary,
            'time_series': {
                'step': list(range(len(entropy_metrics['shannon_entropy']))),
                'shannon_entropy': [float(x) for x in entropy_metrics['shannon_entropy']],
                'high_order_entropy': [float(x) for x in entropy_metrics.get('high_order_entropy', [])],
                'cpu_time': [float(x) for x in computational_metrics['cpu_time']],
                'memory_mb': [float(x) for x in computational_metrics['memory_usage']],
                'step_time': [float(x) for x in computational_metrics['step_times']],
            },
            'status': 'success'
        }
    except Exception as e:
        return {
            'simulation': sim_name,
            'mutated': mutated,
            'steps': steps,
            'status': 'error',
            'error': str(e)
        }


def collect_all_data():
    """Collect data for all simulations, both mutated and non-mutated"""
    all_results = []
    
    print("=" * 70)
    print("Collecting Mutation Comparison Data")
    print("=" * 70)
    
    for sim_name, (sim_class, config) in SIMULATIONS.items():
        print(f"\n[{sim_name}]", end=' ', flush=True)
        for steps in STEP_COUNTS:
            # Run without mutations
            print(f"Normal@{steps}...", end=' ', flush=True)
            result_normal = run_simulation_with_mutations(sim_name, sim_class, config, steps, mutated=False)
            all_results.append(result_normal)
            
            # Run with mutations
            print(f"Mutated@{steps}...", end=' ', flush=True)
            result_mutated = run_simulation_with_mutations(sim_name, sim_class, config, steps, mutated=True)
            all_results.append(result_mutated)
        
        print("✓")
    
    print(f"\n{'=' * 70}")
    print(f"Collected {len(all_results)} simulation runs")
    print(f"{'=' * 70}\n")
    
    return all_results


def calculate_differences(all_results: List[Dict[str, Any]]) -> pd.DataFrame:
    """Calculate differences between mutated and non-mutated versions"""
    # Group by simulation and steps
    grouped = defaultdict(dict)
    
    for result in all_results:
        if result.get('status') != 'success':
            continue
        
        key = (result['simulation'], result['steps'])
        if result['mutated']:
            grouped[key]['mutated'] = result
        else:
            grouped[key]['normal'] = result
    
    # Calculate differences
    differences = []
    
    for (sim_name, steps), data in grouped.items():
        if 'normal' not in data or 'mutated' not in data:
            continue
        
        normal = data['normal']
        mutated = data['mutated']
        
        normal_summary = normal['summary']
        mutated_summary = mutated['summary']
        
        # Calculate differences
        diff = {
            'simulation': sim_name,
            'steps': steps,
            'shannon_entropy_diff': mutated_summary.get('avg_entropy', 0) - normal_summary.get('avg_entropy', 0),
            'shannon_entropy_pct_change': ((mutated_summary.get('avg_entropy', 0) - normal_summary.get('avg_entropy', 0)) / 
                                          max(normal_summary.get('avg_entropy', 0), 1e-10)) * 100,
            'high_order_entropy_diff': (mutated_summary.get('avg_high_order_entropy', 0) - 
                                        normal_summary.get('avg_high_order_entropy', 0)),
            'high_order_entropy_pct_change': ((mutated_summary.get('avg_high_order_entropy', 0) - 
                                              normal_summary.get('avg_high_order_entropy', 0)) / 
                                             max(normal_summary.get('avg_high_order_entropy', 0), 1e-10)) * 100,
            'cpu_time_diff': mutated_summary.get('total_cpu_time', 0) - normal_summary.get('total_cpu_time', 0),
            'cpu_time_pct_change': ((mutated_summary.get('total_cpu_time', 0) - normal_summary.get('total_cpu_time', 0)) / 
                                    max(normal_summary.get('total_cpu_time', 0), 1e-10)) * 100,
            'memory_diff': mutated_summary.get('max_memory_mb', 0) - normal_summary.get('max_memory_mb', 0),
            'memory_pct_change': ((mutated_summary.get('max_memory_mb', 0) - normal_summary.get('max_memory_mb', 0)) / 
                                  max(normal_summary.get('max_memory_mb', 0), 1e-10)) * 100,
            'normal_shannon': normal_summary.get('avg_entropy', 0),
            'mutated_shannon': mutated_summary.get('avg_entropy', 0),
            'normal_high_order': normal_summary.get('avg_high_order_entropy', 0),
            'mutated_high_order': mutated_summary.get('avg_high_order_entropy', 0),
        }
        
        differences.append(diff)
    
    return pd.DataFrame(differences)


def generate_comparison_plots(df: pd.DataFrame, all_results: List[Dict[str, Any]], output_dir: Path):
    """Generate comparison plots"""
    plots = {}
    
    # Use greenscale colormap
    cmap = plt.cm.Greens
    
    # 1. Shannon Entropy Comparison (Bar Chart)
    fig, ax = plt.subplots(figsize=(14, 8))
    sims = df['simulation'].unique()
    x = np.arange(len(sims))
    width = 0.35
    
    normal_vals = []
    mutated_vals = []
    for sim in sims:
        sim_data = df[df['simulation'] == sim]
        normal_vals.append(sim_data['normal_shannon'].mean())
        mutated_vals.append(sim_data['mutated_shannon'].mean())
    
    bars1 = ax.bar(x - width/2, normal_vals, width, label='Normal', color=cmap(0.4), alpha=0.8)
    bars2 = ax.bar(x + width/2, mutated_vals, width, label='Mutated', color=cmap(0.7), alpha=0.8)
    
    ax.set_xlabel('Simulation', fontsize=12)
    ax.set_ylabel('Average Shannon Entropy', fontsize=12)
    ax.set_title('Shannon Entropy: Normal vs Mutated', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels([s.replace('_', ' ').title() for s in sims], rotation=45, ha='right')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plot_path = output_dir / 'mutation_shannon_entropy_comparison.png'
    plt.savefig(plot_path, dpi=150, bbox_inches='tight')
    plt.close()
    plots['shannon_comparison'] = plot_path
    
    # 2. High-Order Entropy Comparison
    fig, ax = plt.subplots(figsize=(14, 8))
    normal_vals = []
    mutated_vals = []
    for sim in sims:
        sim_data = df[df['simulation'] == sim]
        normal_vals.append(sim_data['normal_high_order'].mean())
        mutated_vals.append(sim_data['mutated_high_order'].mean())
    
    bars1 = ax.bar(x - width/2, normal_vals, width, label='Normal', color=cmap(0.4), alpha=0.8)
    bars2 = ax.bar(x + width/2, mutated_vals, width, label='Mutated', color=cmap(0.7), alpha=0.8)
    
    ax.set_xlabel('Simulation', fontsize=12)
    ax.set_ylabel('Average High-Order Entropy', fontsize=12)
    ax.set_title('High-Order Entropy: Normal vs Mutated', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels([s.replace('_', ' ').title() for s in sims], rotation=45, ha='right')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plot_path = output_dir / 'mutation_high_order_entropy_comparison.png'
    plt.savefig(plot_path, dpi=150, bbox_inches='tight')
    plt.close()
    plots['high_order_comparison'] = plot_path
    
    # 3. Percentage Change Heatmap
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # Create pivot table for percentage changes
    pivot_data = df.pivot_table(
        values='shannon_entropy_pct_change',
        index='simulation',
        columns='steps',
        aggfunc='mean'
    )
    
    im = ax.imshow(pivot_data.values, cmap='RdYlGn', aspect='auto', vmin=-20, vmax=20)
    ax.set_xticks(range(len(pivot_data.columns)))
    ax.set_xticklabels(pivot_data.columns)
    ax.set_yticks(range(len(pivot_data.index)))
    ax.set_yticklabels([s.replace('_', ' ').title() for s in pivot_data.index])
    ax.set_xlabel('Steps', fontsize=12)
    ax.set_ylabel('Simulation', fontsize=12)
    ax.set_title('Shannon Entropy % Change (Mutated vs Normal)', fontsize=14, fontweight='bold')
    
    # Add text annotations
    for i in range(len(pivot_data.index)):
        for j in range(len(pivot_data.columns)):
            text = ax.text(j, i, f'{pivot_data.values[i, j]:.1f}%',
                          ha="center", va="center", color="black", fontsize=8)
    
    plt.colorbar(im, ax=ax, label='% Change')
    plt.tight_layout()
    plot_path = output_dir / 'mutation_percentage_change_heatmap.png'
    plt.savefig(plot_path, dpi=150, bbox_inches='tight')
    plt.close()
    plots['heatmap'] = plot_path
    
    # 4. Time Series Comparison (for a few key simulations)
    key_sims = ['conway_2d', 'tierra', 'avida', 'genetic_algorithm']
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes = axes.flatten()
    
    for idx, sim_name in enumerate(key_sims):
        ax = axes[idx]
        sim_results = [r for r in all_results if r.get('simulation') == sim_name and r.get('steps') == 500]
        
        for result in sim_results:
            if result.get('status') != 'success':
                continue
            
            ts = result['time_series']
            label = 'Mutated' if result['mutated'] else 'Normal'
            color = cmap(0.7) if result['mutated'] else cmap(0.4)
            
            ax.plot(ts['step'], ts['shannon_entropy'], label=label, color=color, alpha=0.8)
        
        ax.set_xlabel('Step', fontsize=10)
        ax.set_ylabel('Shannon Entropy', fontsize=10)
        ax.set_title(sim_name.replace('_', ' ').title(), fontsize=11, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plot_path = output_dir / 'mutation_time_series_comparison.png'
    plt.savefig(plot_path, dpi=150, bbox_inches='tight')
    plt.close()
    plots['time_series'] = plot_path
    
    # 5. Computational Cost Comparison
    fig, ax = plt.subplots(figsize=(14, 8))
    normal_cpu = []
    mutated_cpu = []
    for sim in sims:
        sim_data = df[df['simulation'] == sim]
        normal_cpu.append(sim_data['normal_shannon'].mean())  # Using as proxy, will fix
        mutated_cpu.append(sim_data['mutated_shannon'].mean())
    
    # Actually calculate CPU time differences
    normal_cpu = []
    mutated_cpu = []
    for sim in sims:
        sim_normal = [r for r in all_results if r.get('simulation') == sim and 
                     not r.get('mutated', False) and r.get('status') == 'success']
        sim_mutated = [r for r in all_results if r.get('simulation') == sim and 
                      r.get('mutated', False) and r.get('status') == 'success']
        
        if sim_normal and sim_mutated:
            normal_cpu.append(np.mean([r['summary'].get('total_cpu_time', 0) for r in sim_normal]))
            mutated_cpu.append(np.mean([r['summary'].get('total_cpu_time', 0) for r in sim_mutated]))
        else:
            normal_cpu.append(0)
            mutated_cpu.append(0)
    
    bars1 = ax.bar(x - width/2, normal_cpu, width, label='Normal', color=cmap(0.4), alpha=0.8)
    bars2 = ax.bar(x + width/2, mutated_cpu, width, label='Mutated', color=cmap(0.7), alpha=0.8)
    
    ax.set_xlabel('Simulation', fontsize=12)
    ax.set_ylabel('Total CPU Time (seconds)', fontsize=12)
    ax.set_title('Computational Cost: Normal vs Mutated', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels([s.replace('_', ' ').title() for s in sims], rotation=45, ha='right')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plot_path = output_dir / 'mutation_computational_cost_comparison.png'
    plt.savefig(plot_path, dpi=150, bbox_inches='tight')
    plt.close()
    plots['computational'] = plot_path
    
    return plots


def generate_report(df: pd.DataFrame, plots: Dict[str, Path], output_dir: Path):
    """Generate markdown report"""
    report_path = output_dir / 'MUTATION_COMPARISON_REPORT.md'
    
    with open(report_path, 'w') as f:
        f.write("# Mutation Effects Analysis Report\n\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"Mutation Rate: {MUTATION_RATE * 100:.2f}%\n\n")
        
        f.write("## Summary Statistics\n\n")
        
        # Overall statistics
        f.write("### Overall Impact of Mutations\n\n")
        f.write(f"- **Average Shannon Entropy Change**: {df['shannon_entropy_diff'].mean():.4f} ")
        f.write(f"({df['shannon_entropy_pct_change'].mean():.2f}%)\n")
        f.write(f"- **Average High-Order Entropy Change**: {df['high_order_entropy_diff'].mean():.4f} ")
        f.write(f"({df['high_order_entropy_pct_change'].mean():.2f}%)\n")
        f.write(f"- **Average CPU Time Change**: {df['cpu_time_diff'].mean():.4f}s ")
        f.write(f"({df['cpu_time_pct_change'].mean():.2f}%)\n\n")
        
        # Per-simulation statistics
        f.write("### Per-Simulation Statistics\n\n")
        f.write("| Simulation | Avg Shannon Δ | Avg High-Order Δ | CPU Time Δ |\n")
        f.write("|------------|---------------|------------------|------------|\n")
        
        for sim in df['simulation'].unique():
            sim_data = df[df['simulation'] == sim]
            f.write(f"| {sim.replace('_', ' ').title()} | ")
            f.write(f"{sim_data['shannon_entropy_diff'].mean():.4f} | ")
            f.write(f"{sim_data['high_order_entropy_diff'].mean():.4f} | ")
            f.write(f"{sim_data['cpu_time_diff'].mean():.4f}s |\n")
        
        f.write("\n## Visualizations\n\n")
        
        for plot_name, plot_path in plots.items():
            rel_path = plot_path.relative_to(output_dir)
            f.write(f"### {plot_name.replace('_', ' ').title()}\n\n")
            f.write(f"![{plot_name}]({rel_path})\n\n")
        
        f.write("\n## Detailed Comparison Table\n\n")
        f.write(df.to_markdown(index=False))
        f.write("\n")
    
    print(f"✓ Report saved: {report_path}")
    return report_path


def main():
    """Main function"""
    output_dir = Path('data/processed/mutation_analysis')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Collect data
    all_results = collect_all_data()
    
    # Save raw data
    data_file = output_dir / 'mutation_comparison_data.json'
    with open(data_file, 'w') as f:
        json.dump(all_results, f, indent=2, default=str)
    print(f"✓ Raw data saved: {data_file}")
    
    # Calculate differences
    df = calculate_differences(all_results)
    
    # Save differences CSV
    csv_file = output_dir / 'mutation_differences.csv'
    df.to_csv(csv_file, index=False)
    print(f"✓ Differences CSV saved: {csv_file}")
    
    # Generate plots
    print("\nGenerating comparison plots...")
    plots = generate_comparison_plots(df, all_results, output_dir)
    print(f"✓ Generated {len(plots)} plots")
    
    # Generate report
    print("\nGenerating report...")
    report_path = generate_report(df, plots, output_dir)
    
    print(f"\n{'=' * 70}")
    print("Mutation Analysis Complete!")
    print(f"{'=' * 70}")
    print(f"\n📊 Report: {report_path}")
    print(f"📈 Plots: {output_dir}")
    print(f"💾 Data: {data_file}")
    print(f"📋 CSV: {csv_file}\n")


if __name__ == '__main__':
    main()

