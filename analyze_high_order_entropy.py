#!/usr/bin/env python3
"""Analyze high-order entropy across all computational life forms

Generates plots and summaries of high-order entropy metrics for all simulations.
High-order entropy = Shannon entropy - normalized Kolmogorov complexity

Reference: "Computational Life: How Well-formed, Self-replicating Programs Emerge 
from Simple Interaction" (arXiv:2406.19108)
"""

import sys
sys.path.insert(0, '.')

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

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
    'boids': (Boids, {'num_boids': 30, 'width': 400, 'height': 300}),
    'genetic_algorithm': (GeneticAlgorithm, {'population_size': 30, 'genome_length': 15}),
    'tierra': (Tierra, {'memory_size': 5000, 'num_creatures': 5}),
    'lenia': (Lenia, {'width': 50, 'height': 50}),
    'stringmol': (Stringmol, {'num_strings': 15, 'max_length': 30}),
    'avida': (Avida, {'memory_size': 5000, 'num_creatures': 5}),
    'xenobots': (Xenobots, {'num_xenobots': 3, 'cells_per_xenobot': 50, 'world_size': 200}),
    'bff_brainfuck': (BFFSymbiosis, {'language': 'brainfuck', 'num_programs': 10, 'max_code_length': 50}),
    'bff_forth': (BFFSymbiosis, {'language': 'forth', 'num_programs': 10, 'max_code_length': 50}),
}


def run_simulation_analysis(sim_name: str, sim_class, config: Dict[str, Any], 
                           steps: int = 500) -> Dict[str, Any]:
    """Run simulation and collect high-order entropy metrics"""
    print(f"  [{sim_name}] Running {steps} steps...", end=' ', flush=True)
    
    try:
        sim = sim_class(config=config)
        sim.run(steps=steps, collect_metrics=True)
        
        metrics = sim.get_metrics_summary()
        entropy_metrics = sim.metrics['entropy']
        
        result = {
            'simulation': sim_name,
            'steps': steps,
            'avg_shannon_entropy': metrics.get('avg_entropy', 0.0),
            'final_shannon_entropy': metrics.get('final_entropy', 0.0),
            'avg_high_order_entropy': metrics.get('avg_high_order_entropy', 0.0),
            'final_high_order_entropy': metrics.get('final_high_order_entropy', 0.0),
            'shannon_entropy_series': entropy_metrics.get('shannon_entropy', []),
            'high_order_entropy_series': entropy_metrics.get('high_order_entropy', []),
            'status': 'success'
        }
        
        print(f"✓ (HOE: {result['avg_high_order_entropy']:.4f})")
        return result
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return {
            'simulation': sim_name,
            'status': 'error',
            'error': str(e)
        }


def generate_plots(results: List[Dict[str, Any]], output_dir: Path):
    """Generate plots of high-order entropy"""
    
    # Filter successful results
    successful = [r for r in results if r.get('status') == 'success']
    
    if not successful:
        print("No successful simulations to plot")
        return
    
    # 1. Bar chart comparing average high-order entropy
    fig, ax = plt.subplots(figsize=(12, 6))
    sim_names = [r['simulation'] for r in successful]
    hoe_values = [r['avg_high_order_entropy'] for r in successful]
    
    bars = ax.bar(range(len(sim_names)), hoe_values, color='steelblue', alpha=0.7)
    ax.set_xlabel('Simulation', fontsize=12)
    ax.set_ylabel('Average High-Order Entropy (bits)', fontsize=12)
    ax.set_title('High-Order Entropy Across Computational Life Forms', fontsize=14, weight='bold')
    ax.set_xticks(range(len(sim_names)))
    ax.set_xticklabels(sim_names, rotation=45, ha='right')
    ax.grid(True, alpha=0.3, axis='y')
    
    # Add value labels on bars
    for i, (bar, val) in enumerate(zip(bars, hoe_values)):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{val:.3f}', ha='center', va='bottom', fontsize=8)
    
    plt.tight_layout()
    plt.savefig(output_dir / 'high_order_entropy_comparison.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Saved: high_order_entropy_comparison.png")
    
    # 2. Time series plot (first 10 simulations)
    fig, axes = plt.subplots(2, 5, figsize=(20, 8))
    axes = axes.flatten()
    
    for idx, result in enumerate(successful[:10]):
        if idx >= len(axes):
            break
        
        ax = axes[idx]
        hoe_series = result.get('high_order_entropy_series', [])
        shannon_series = result.get('shannon_entropy_series', [])
        
        if hoe_series and len(hoe_series) > 0:
            # Ensure both series have same length
            min_len = min(len(hoe_series), len(shannon_series))
            hoe_series = hoe_series[:min_len]
            shannon_series = shannon_series[:min_len]
            
            steps = range(len(hoe_series))
            ax.plot(steps, hoe_series, label='High-Order Entropy', color='steelblue', linewidth=1.5)
            if len(shannon_series) == len(hoe_series):
                ax.plot(steps, shannon_series, label='Shannon Entropy', color='gray', 
                       alpha=0.5, linewidth=1, linestyle='--')
            ax.set_title(result['simulation'], fontsize=10)
            ax.set_xlabel('Step')
            ax.set_ylabel('Entropy (bits)')
            ax.legend(fontsize=8)
            ax.grid(True, alpha=0.3)
    
    # Hide unused subplots
    for idx in range(len(successful), len(axes)):
        axes[idx].axis('off')
    
    plt.suptitle('High-Order Entropy Evolution Over Time', fontsize=14, weight='bold', y=1.02)
    plt.tight_layout()
    plt.savefig(output_dir / 'high_order_entropy_timeseries.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Saved: high_order_entropy_timeseries.png")
    
    # 3. Scatter plot: Shannon vs High-Order Entropy
    fig, ax = plt.subplots(figsize=(10, 8))
    
    shannon_vals = [r['avg_shannon_entropy'] for r in successful]
    hoe_vals = [r['avg_high_order_entropy'] for r in successful]
    sim_names_short = [r['simulation'] for r in successful]
    
    scatter = ax.scatter(shannon_vals, hoe_vals, s=100, alpha=0.6, c=range(len(successful)), 
                        cmap='viridis', edgecolors='black', linewidth=1)
    
    # Add labels
    for i, name in enumerate(sim_names_short):
        ax.annotate(name, (shannon_vals[i], hoe_vals[i]), 
                   fontsize=8, alpha=0.7, xytext=(5, 5), textcoords='offset points')
    
    ax.set_xlabel('Average Shannon Entropy (bits)', fontsize=12)
    ax.set_ylabel('Average High-Order Entropy (bits)', fontsize=12)
    ax.set_title('Shannon Entropy vs High-Order Entropy', fontsize=14, weight='bold')
    ax.grid(True, alpha=0.3)
    
    # Add diagonal line (y = x)
    max_val = max(max(shannon_vals), max(hoe_vals))
    ax.plot([0, max_val], [0, max_val], 'r--', alpha=0.3, label='y=x')
    ax.legend()
    
    plt.tight_layout()
    plt.savefig(output_dir / 'shannon_vs_high_order_entropy.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Saved: shannon_vs_high_order_entropy.png")


def generate_step_comparison(all_results: Dict[int, List[Dict[str, Any]]], output_dir: Path):
    """Generate comparison plots between different step counts"""
    
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    
    # Get successful results for each step count
    results_500 = [r for r in all_results.get(500, []) if r.get('status') == 'success']
    results_5000 = [r for r in all_results.get(5000, []) if r.get('status') == 'success']
    
    # Create mapping by simulation name
    results_500_dict = {r['simulation']: r for r in results_500}
    results_5000_dict = {r['simulation']: r for r in results_5000}
    
    # Find common simulations
    common_sims = set(results_500_dict.keys()) & set(results_5000_dict.keys())
    common_sims = sorted(list(common_sims))
    
    if not common_sims:
        print("  No common simulations to compare")
        return
    
    # Plot 1: Average high-order entropy comparison
    ax = axes[0]
    hoe_500 = [results_500_dict[s]['avg_high_order_entropy'] for s in common_sims]
    hoe_5000 = [results_5000_dict[s]['avg_high_order_entropy'] for s in common_sims]
    
    x = np.arange(len(common_sims))
    width = 0.35
    
    bars1 = ax.bar(x - width/2, hoe_500, width, label='500 steps', alpha=0.7, color='steelblue')
    bars2 = ax.bar(x + width/2, hoe_5000, width, label='5000 steps', alpha=0.7, color='coral')
    
    ax.set_xlabel('Simulation', fontsize=12)
    ax.set_ylabel('Average High-Order Entropy (bits)', fontsize=12)
    ax.set_title('High-Order Entropy: 500 vs 5000 Steps', fontsize=14, weight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(common_sims, rotation=45, ha='right')
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    
    # Plot 2: Scatter plot
    ax = axes[1]
    ax.scatter(hoe_500, hoe_5000, s=100, alpha=0.6, edgecolors='black', linewidth=1)
    
    # Add labels
    for i, name in enumerate(common_sims):
        ax.annotate(name, (hoe_500[i], hoe_5000[i]), 
                   fontsize=8, alpha=0.7, xytext=(5, 5), textcoords='offset points')
    
    # Add diagonal line
    min_val = min(min(hoe_500), min(hoe_5000))
    max_val = max(max(hoe_500), max(hoe_5000))
    ax.plot([min_val, max_val], [min_val, max_val], 'r--', alpha=0.3, label='y=x')
    
    ax.set_xlabel('High-Order Entropy at 500 steps (bits)', fontsize=12)
    ax.set_ylabel('High-Order Entropy at 5000 steps (bits)', fontsize=12)
    ax.set_title('High-Order Entropy Evolution', fontsize=14, weight='bold')
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / 'high_order_entropy_step_comparison.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Saved: high_order_entropy_step_comparison.png")


def generate_summary_table(results: List[Dict[str, Any]], output_dir: Path):
    """Generate summary table as CSV and markdown"""
    
    successful = [r for r in results if r.get('status') == 'success']
    
    # Create DataFrame
    df_data = []
    for r in successful:
        df_data.append({
            'Simulation': r['simulation'],
            'Steps': r['steps'],
            'Avg Shannon Entropy': f"{r['avg_shannon_entropy']:.4f}",
            'Final Shannon Entropy': f"{r['final_shannon_entropy']:.4f}",
            'Avg High-Order Entropy': f"{r['avg_high_order_entropy']:.4f}",
            'Final High-Order Entropy': f"{r['final_high_order_entropy']:.4f}",
        })
    
    df = pd.DataFrame(df_data)
    
    # Save CSV
    csv_path = output_dir / 'high_order_entropy_summary.csv'
    df.to_csv(csv_path, index=False)
    print(f"  ✓ Saved: high_order_entropy_summary.csv")
    
    # Save Markdown table
    md_path = output_dir / 'high_order_entropy_summary.md'
    with open(md_path, 'w') as f:
        f.write("# High-Order Entropy Summary\n\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("High-order entropy = Shannon entropy - normalized Kolmogorov complexity\n\n")
        f.write("Reference: \"Computational Life: How Well-formed, Self-replicating Programs Emerge from Simple Interaction\" (arXiv:2406.19108)\n\n")
        f.write(df.to_markdown(index=False))
        f.write("\n\n")
    
    print(f"  ✓ Saved: high_order_entropy_summary.md")
    
    return df


def main():
    """Main analysis function"""
    output_dir = Path('data/processed/high_order_entropy')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Run at default step counts
    steps_list = DEFAULT_STEP_COUNTS
    
    all_results = {}
    
    for steps in steps_list:
        print("=" * 70)
        print(f"High-Order Entropy Analysis - {steps} steps")
        print("=" * 70)
        print("\nRunning simulations and collecting high-order entropy metrics...\n")
        
        results = []
        for sim_name, (sim_class, config) in SIMULATIONS.items():
            result = run_simulation_analysis(sim_name, sim_class, config, steps=steps)
            results.append(result)
        
        all_results[steps] = results
        
        # Generate plots and summaries for this step count
        step_output_dir = output_dir / f'step_{steps}'
        step_output_dir.mkdir(parents=True, exist_ok=True)
        
        print(f"\n{'=' * 70}")
        print(f"Generating plots and summaries for {steps} steps...")
        print(f"{'=' * 70}\n")
        
        # Generate plots
        generate_plots(results, step_output_dir)
        
        # Generate summary table
        df = generate_summary_table(results, step_output_dir)
        
        # Save full results JSON
        json_path = step_output_dir / 'high_order_entropy_results.json'
        # Convert numpy arrays to lists for JSON serialization
        json_results = []
        for r in results:
            json_r = r.copy()
            if 'shannon_entropy_series' in json_r:
                json_r['shannon_entropy_series'] = [float(x) for x in json_r['shannon_entropy_series']]
            if 'high_order_entropy_series' in json_r:
                json_r['high_order_entropy_series'] = [float(x) for x in json_r['high_order_entropy_series']]
            json_results.append(json_r)
        
        with open(json_path, 'w') as f:
            json.dump(json_results, f, indent=2)
        print(f"  ✓ Saved: high_order_entropy_results.json")
        
        print(f"\n{'=' * 70}")
        print(f"Results saved to: {step_output_dir}")
        print(f"{'=' * 70}\n")
        
        # Print summary
        print(f"\nSummary Statistics ({steps} steps):")
        print("-" * 70)
        successful = [r for r in results if r.get('status') == 'success']
        hoe_values = [r['avg_high_order_entropy'] for r in successful]
        if hoe_values:
            print(f"Average High-Order Entropy: {np.mean(hoe_values):.4f} bits")
            print(f"Std Dev: {np.std(hoe_values):.4f} bits")
            print(f"Min: {np.min(hoe_values):.4f} bits ({successful[np.argmin(hoe_values)]['simulation']})")
            print(f"Max: {np.max(hoe_values):.4f} bits ({successful[np.argmax(hoe_values)]['simulation']})")
        print()
    
    # Generate comparison plot between 500 and 5000 steps
    print("=" * 70)
    print("Generating comparison between step counts...")
    print("=" * 70)
    generate_step_comparison(all_results, output_dir)
    
    print(f"\n{'=' * 70}")
    print("Generating plots and summaries...")
    print(f"{'=' * 70}\n")
    
    # Generate plots
    generate_plots(results, output_dir)
    
    # Generate summary table
    df = generate_summary_table(results, output_dir)
    
    # Save full results JSON
    json_path = output_dir / 'high_order_entropy_results.json'
    # Convert numpy arrays to lists for JSON serialization
    json_results = []
    for r in results:
        json_r = r.copy()
        if 'shannon_entropy_series' in json_r:
            json_r['shannon_entropy_series'] = [float(x) for x in json_r['shannon_entropy_series']]
        if 'high_order_entropy_series' in json_r:
            json_r['high_order_entropy_series'] = [float(x) for x in json_r['high_order_entropy_series']]
        json_results.append(json_r)
    
    with open(json_path, 'w') as f:
        json.dump(json_results, f, indent=2)
    print(f"  ✓ Saved: high_order_entropy_results.json")
    
    print(f"\n{'=' * 70}")
    print(f"Results saved to: {output_dir}")
    print(f"{'=' * 70}\n")
    
    # Print summary
    print("\nSummary Statistics:")
    print("-" * 70)
    successful = [r for r in results if r.get('status') == 'success']
    hoe_values = [r['avg_high_order_entropy'] for r in successful]
    if hoe_values:
        print(f"Average High-Order Entropy: {np.mean(hoe_values):.4f} bits")
        print(f"Std Dev: {np.std(hoe_values):.4f} bits")
        print(f"Min: {np.min(hoe_values):.4f} bits ({successful[np.argmin(hoe_values)]['simulation']})")
        print(f"Max: {np.max(hoe_values):.4f} bits ({successful[np.argmax(hoe_values)]['simulation']})")
    print()


if __name__ == '__main__':
    main()
