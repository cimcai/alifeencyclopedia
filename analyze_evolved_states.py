#!/usr/bin/env python3
"""Analyze high-order entropy in evolved/converged states

This script runs simulations until convergence (or for extended periods) and
analyzes high-order entropy at different stages:
- Initial state
- Mid-run (before convergence)
- Converged state (after convergence detected)

Focuses on systems that actually evolve:
- Genetic Algorithms (fitness convergence)
- Tierra/Avida (creature evolution)
- BFF (program evolution)
- Stringmol (catalytic cycles)
"""

import sys
sys.path.insert(0, '.')

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from collections import deque

# Import simulations
from simulations.genetic_algorithms import GeneticAlgorithm
from simulations.tierra import Tierra
from simulations.avida import Avida
from simulations.symbiosis import BFFSymbiosis
from simulations.stringmol import Stringmol
from analysis.metrics.entropy import EntropyMetrics

# Simulations that evolve
EVOLVING_SIMULATIONS = {
    'genetic_algorithm': (
        GeneticAlgorithm,
        {
            'population_size': 50,
            'genome_length': 30,
            'mutation_rate': 0.01,
            'crossover_rate': 0.7,
            'selection_method': 'tournament',
            'tournament_size': 3,
            'elitism': 2,
            'genome_type': 'binary'
        }
    ),
    'tierra': (
        Tierra,
        {
            'memory_size': 10000,
            'num_creatures': 10,
            'mutation_rate': 0.001,
            'slice_quantum': 100
        }
    ),
    'avida': (
        Avida,
        {
            'memory_size': 10000,
            'num_creatures': 10,
            'mutation_rate': 0.001,
            'slice_quantum': 100,
            'energy_per_instruction': 1,
            'replication_threshold': 2000
        }
    ),
    'bff_brainfuck': (
        BFFSymbiosis,
        {
            'language': 'brainfuck',
            'num_programs': 20,
            'memory_size': 30000,
            'program_length': 64,
            'mutation_rate': 0.01,
            'replication_threshold': 1000,
            'symbiosis_benefit': 0.1,
            'use_random_chars': True
        }
    ),
    'stringmol': (
        Stringmol,
        {
            'alphabet': ['A', 'B', 'C', 'D'],
            'num_strings': 20,
            'max_length': 50,
            'mutation_rate': 0.01,
            'reaction_rate': 0.1,
            'catalysis_prob': 0.3
        }
    ),
}

# Convergence detection parameters
CONVERGENCE_WINDOW = 50  # Number of steps to check for stability
CONVERGENCE_THRESHOLD = 0.01  # Relative change threshold for convergence
MAX_STEPS = 10000  # Maximum steps before giving up


def detect_convergence_fitness(sim: GeneticAlgorithm, window: int = CONVERGENCE_WINDOW) -> Tuple[bool, float]:
    """Detect convergence for Genetic Algorithm based on fitness stability"""
    if sim.generation < window:
        return False, 0.0
    
    # Get recent fitness values
    recent_fitness = sim.fitness_scores[-window:] if hasattr(sim, 'fitness_history') else None
    
    if recent_fitness is None or len(recent_fitness) < window:
        # Use current fitness scores
        if len(sim.fitness_scores) < window:
            return False, 0.0
        recent_fitness = sim.fitness_scores[-window:]
    
    # Check if fitness has stabilized
    mean_fitness = np.mean(recent_fitness)
    std_fitness = np.std(recent_fitness)
    
    if mean_fitness == 0:
        return False, 0.0
    
    cv = std_fitness / mean_fitness  # Coefficient of variation
    converged = cv < CONVERGENCE_THRESHOLD
    
    return converged, mean_fitness


def detect_convergence_population(sim, window: int = CONVERGENCE_WINDOW) -> Tuple[bool, int]:
    """Detect convergence based on population stability"""
    if sim.step_count < window:
        return False, 0
    
    # For Tierra/Avida: check creature count stability
    if hasattr(sim, 'creatures'):
        recent_counts = []
        # We'd need to track this, so for now use current count
        current_count = len([c for c in sim.creatures if c.get('alive', True)])
        return False, current_count  # Can't detect without history
    
    return False, 0


def get_genome_state(sim) -> Optional[np.ndarray]:
    """Extract genome/code state from simulation"""
    if isinstance(sim, GeneticAlgorithm):
        # Concatenate all genomes
        if sim.population is not None and len(sim.population) > 0:
            return sim.population.flatten()
    
    elif isinstance(sim, (Tierra, Avida)):
        # Extract creature code
        if hasattr(sim, 'creatures') and sim.creatures:
            codes = []
            for creature in sim.creatures:
                if creature.get('alive', True):
                    start = creature['start']
                    end = creature['end']
                    codes.append(sim.memory[start:end])
            if codes:
                return np.concatenate(codes)
    
    elif isinstance(sim, BFFSymbiosis):
        # Extract program codes
        if hasattr(sim, 'programs') and sim.programs:
            codes = []
            for prog in sim.programs:
                if 'code' in prog:
                    codes.append(np.array([ord(c) for c in prog['code']]))
            if codes:
                return np.concatenate(codes)
    
    elif isinstance(sim, Stringmol):
        # Extract strings
        if hasattr(sim, 'strings') and sim.strings:
            all_strings = []
            for s in sim.strings:
                all_strings.extend([ord(c) for c in s])
            if all_strings:
                return np.array(all_strings)
    
    return None


def analyze_evolved_state(sim_name: str, sim_class, config: Dict[str, Any],
                          max_steps: int = MAX_STEPS) -> Dict[str, Any]:
    """Run simulation until convergence and analyze HOE at different stages"""
    print(f"\n[{sim_name}] Starting evolution analysis...")
    
    entropy_calc = EntropyMetrics()
    results = {
        'simulation': sim_name,
        'initial_hoe': 0.0,
        'mid_run_hoe': 0.0,
        'converged_hoe': 0.0,
        'converged': False,
        'convergence_step': None,
        'final_step': 0,
        'initial_shannon': 0.0,
        'mid_run_shannon': 0.0,
        'converged_shannon': 0.0,
        'status': 'running'
    }
    
    try:
        # Initialize simulation
        sim = sim_class(config=config)
        
        # Measure initial state
        initial_state = get_genome_state(sim)
        if initial_state is not None and len(initial_state) > 0:
            results['initial_shannon'] = entropy_calc.shannon_entropy(initial_state)
            results['initial_hoe'] = entropy_calc.high_order_entropy(initial_state)
            print(f"  Initial: Shannon={results['initial_shannon']:.4f}, HOE={results['initial_hoe']:.4f}")
        
        # Run simulation, checking for convergence
        convergence_check_interval = 50
        mid_run_step = max_steps // 3
        
        for step in range(max_steps):
            sim.step()
            
            # Measure mid-run state
            if step == mid_run_step:
                mid_state = get_genome_state(sim)
                if mid_state is not None and len(mid_state) > 0:
                    results['mid_run_shannon'] = entropy_calc.shannon_entropy(mid_state)
                    results['mid_run_hoe'] = entropy_calc.high_order_entropy(mid_state)
                    print(f"  Mid-run (step {step}): Shannon={results['mid_run_shannon']:.4f}, HOE={results['mid_run_hoe']:.4f}")
            
            # Check for convergence periodically
            if step % convergence_check_interval == 0 and step >= CONVERGENCE_WINDOW:
                if isinstance(sim, GeneticAlgorithm):
                    converged, fitness = detect_convergence_fitness(sim)
                    if converged:
                        results['converged'] = True
                        results['convergence_step'] = step
                        print(f"  ✓ Converged at step {step} (fitness={fitness:.4f})")
                        break
        
        # Final state (converged or max steps)
        final_state = get_genome_state(sim)
        if final_state is not None and len(final_state) > 0:
            results['converged_shannon'] = entropy_calc.shannon_entropy(final_state)
            results['converged_hoe'] = entropy_calc.high_order_entropy(final_state)
            results['final_step'] = sim.step_count
            print(f"  Final (step {sim.step_count}): Shannon={results['converged_shannon']:.4f}, HOE={results['converged_hoe']:.4f}")
        
        if not results['converged']:
            print(f"  (Did not converge within {max_steps} steps)")
        
        results['status'] = 'success'
        
    except Exception as e:
        print(f"  ✗ Error: {e}")
        import traceback
        traceback.print_exc()
        results['status'] = 'error'
        results['error'] = str(e)
    
    return results


def generate_plots(results: List[Dict[str, Any]], output_dir: Path):
    """Generate plots comparing HOE at different stages"""
    successful = [r for r in results if r.get('status') == 'success']
    
    if not successful:
        print("No successful simulations to plot")
        return
    
    # 1. HOE comparison: Initial vs Mid vs Converged
    fig, ax = plt.subplots(figsize=(14, 6))
    
    sim_names = [r['simulation'] for r in successful]
    x = np.arange(len(sim_names))
    width = 0.25
    
    initial_hoe = [r['initial_hoe'] for r in successful]
    mid_hoe = [r['mid_run_hoe'] for r in successful]
    final_hoe = [r['converged_hoe'] for r in successful]
    
    ax.bar(x - width, initial_hoe, width, label='Initial', alpha=0.8, color='#2ecc71')
    ax.bar(x, mid_hoe, width, label='Mid-Run', alpha=0.8, color='#3498db')
    ax.bar(x + width, final_hoe, width, label='Converged/Final', alpha=0.8, color='#e74c3c')
    
    ax.set_xlabel('Simulation', fontsize=12)
    ax.set_ylabel('High-Order Entropy (bits)', fontsize=12)
    ax.set_title('High-Order Entropy: Initial vs Mid-Run vs Converged States', fontsize=14, weight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(sim_names, rotation=45, ha='right')
    ax.legend()
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(output_dir / 'evolved_states_hoe_comparison.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Saved: evolved_states_hoe_comparison.png")
    
    # 2. HOE Change: Initial → Final
    fig, ax = plt.subplots(figsize=(12, 6))
    
    hoe_change = [r['converged_hoe'] - r['initial_hoe'] for r in successful]
    colors = ['#e74c3c' if c < 0 else '#2ecc71' for c in hoe_change]
    
    bars = ax.bar(sim_names, hoe_change, color=colors, alpha=0.7)
    ax.axhline(y=0, color='black', linestyle='--', linewidth=1)
    ax.set_xlabel('Simulation', fontsize=12)
    ax.set_ylabel('Δ High-Order Entropy (bits)', fontsize=12)
    ax.set_title('Change in High-Order Entropy: Initial → Final', fontsize=14, weight='bold')
    ax.set_xticklabels(sim_names, rotation=45, ha='right')
    ax.grid(True, alpha=0.3, axis='y')
    
    # Add value labels
    for bar, val in zip(bars, hoe_change):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{val:+.4f}', ha='center', va='bottom' if val >= 0 else 'top', fontsize=9)
    
    plt.tight_layout()
    plt.savefig(output_dir / 'evolved_states_hoe_change.png', dpi=150, bbox_inches='tight')
    plt.close()
    print(f"  ✓ Saved: evolved_states_hoe_change.png")
    
    # 3. Convergence status
    fig, ax = plt.subplots(figsize=(10, 6))
    
    converged_sims = [r['simulation'] for r in successful if r.get('converged', False)]
    not_converged = [r['simulation'] for r in successful if not r.get('converged', False)]
    
    if converged_sims or not_converged:
        categories = ['Converged', 'Not Converged']
        counts = [len(converged_sims), len(not_converged)]
        colors = ['#2ecc71', '#e74c3c']
        
        bars = ax.bar(categories, counts, color=colors, alpha=0.7)
        ax.set_ylabel('Number of Simulations', fontsize=12)
        ax.set_title('Convergence Status', fontsize=14, weight='bold')
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels
        for bar, val in zip(bars, counts):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{val}', ha='center', va='bottom', fontsize=12, weight='bold')
        
        plt.tight_layout()
        plt.savefig(output_dir / 'convergence_status.png', dpi=150, bbox_inches='tight')
        plt.close()
        print(f"  ✓ Saved: convergence_status.png")


def generate_report(results: List[Dict[str, Any]], output_dir: Path):
    """Generate markdown report"""
    successful = [r for r in results if r.get('status') == 'success']
    
    report = f"""# Evolved States High-Order Entropy Analysis

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Summary

Analyzed high-order entropy at different stages of evolution:
- **Initial**: Starting state
- **Mid-Run**: Approximately 1/3 through simulation
- **Converged/Final**: After convergence detected or at max steps

## Results

### High-Order Entropy Comparison

| Simulation | Initial HOE | Mid-Run HOE | Final HOE | Δ (Final - Initial) | Converged |
|------------|-------------|-------------|-----------|---------------------|-----------|
"""
    
    for r in successful:
        converged_mark = "✓" if r.get('converged', False) else "✗"
        convergence_info = f" (step {r['convergence_step']})" if r.get('converged') else ""
        report += f"| {r['simulation']} | {r['initial_hoe']:.4f} | {r['mid_run_hoe']:.4f} | {r['converged_hoe']:.4f} | {r['converged_hoe'] - r['initial_hoe']:+.4f} | {converged_mark}{convergence_info} |\n"
    
    report += f"""
### Key Findings

"""
    
    # Find simulations with non-zero HOE
    non_zero = [r for r in successful if abs(r['converged_hoe']) > 0.001]
    if non_zero:
        report += f"- **{len(non_zero)} simulation(s) showed non-zero HOE**: {', '.join([r['simulation'] for r in non_zero])}\n"
    else:
        report += "- **No simulations showed non-zero high-order entropy** (all near zero)\n"
    
    # Find simulations where HOE increased
    increased = [r for r in successful if r['converged_hoe'] > r['initial_hoe'] + 0.001]
    if increased:
        report += f"- **{len(increased)} simulation(s) showed increased HOE**: {', '.join([r['simulation'] for r in increased])}\n"
    
    # Convergence statistics
    converged_count = len([r for r in successful if r.get('converged', False)])
    report += f"""
- **Convergence**: {converged_count}/{len(successful)} simulations converged within {MAX_STEPS} steps

### Visualizations

![HOE Comparison](evolved_states_hoe_comparison.png)

![HOE Change](evolved_states_hoe_change.png)

![Convergence Status](convergence_status.png)

## Detailed Results

"""
    
    for r in successful:
        report += f"""
### {r['simulation']}

- **Initial State**: Shannon={r['initial_shannon']:.4f}, HOE={r['initial_hoe']:.4f}
- **Mid-Run** (step ~{MAX_STEPS//3}): Shannon={r['mid_run_shannon']:.4f}, HOE={r['mid_run_hoe']:.4f}
- **Final State** (step {r['final_step']}): Shannon={r['converged_shannon']:.4f}, HOE={r['converged_hoe']:.4f}
- **Converged**: {'Yes' if r.get('converged', False) else 'No'} {f"(step {r['convergence_step']})" if r.get('converged') else ''}
- **HOE Change**: {r['converged_hoe'] - r['initial_hoe']:+.4f} bits

"""
    
    # Save report
    report_path = output_dir / 'EVOLVED_STATES_REPORT.md'
    with open(report_path, 'w') as f:
        f.write(report)
    print(f"  ✓ Saved: EVOLVED_STATES_REPORT.md")


def main():
    """Main analysis function"""
    output_dir = Path('data/processed/evolved_states_analysis')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("=" * 70)
    print("Evolved States High-Order Entropy Analysis")
    print("=" * 70)
    print("\nAnalyzing high-order entropy in evolved/converged states...")
    print(f"Max steps per simulation: {MAX_STEPS}")
    print(f"Convergence window: {CONVERGENCE_WINDOW} steps")
    print(f"Convergence threshold: {CONVERGENCE_THRESHOLD}")
    print()
    
    results = []
    for sim_name, (sim_class, config) in EVOLVING_SIMULATIONS.items():
        result = analyze_evolved_state(sim_name, sim_class, config, max_steps=MAX_STEPS)
        results.append(result)
    
    print("\n" + "=" * 70)
    print("Generating plots and report...")
    print("=" * 70 + "\n")
    
    # Generate plots
    generate_plots(results, output_dir)
    
    # Generate report
    generate_report(results, output_dir)
    
    # Save raw results
    json_path = output_dir / 'evolved_states_results.json'
    with open(json_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"  ✓ Saved: evolved_states_results.json")
    
    print(f"\n{'=' * 70}")
    print(f"Results saved to: {output_dir}")
    print(f"{'=' * 70}\n")
    
    # Print summary
    successful = [r for r in results if r.get('status') == 'success']
    print("Summary:")
    print(f"  - Successful: {len(successful)}/{len(results)}")
    print(f"  - Converged: {len([r for r in successful if r.get('converged', False)])}/{len(successful)}")
    non_zero = [r for r in successful if abs(r['converged_hoe']) > 0.001]
    print(f"  - Non-zero HOE: {len(non_zero)}/{len(successful)}")
    if non_zero:
        print(f"    Simulations: {', '.join([r['simulation'] for r in non_zero])}")


if __name__ == '__main__':
    main()
