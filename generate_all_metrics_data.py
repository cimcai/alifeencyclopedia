#!/usr/bin/env python3
"""Generate comprehensive data files with all metrics for plotting

Creates CSV and JSON files with:
- Entropy (Shannon, high-order)
- Computational cost (CPU time, memory)
- Energy consumption
- All metrics over time series
"""

import sys
sys.path.insert(0, '.')

import numpy as np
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
    'genetic_algorithm': (GeneticAlgorithm, {'population_size': 30, 'genome_length': 15}),
    'tierra': (Tierra, {'memory_size': 5000, 'num_creatures': 5}),
    'lenia': (Lenia, {'width': 50, 'height': 50}),
    'stringmol': (Stringmol, {'num_strings': 15, 'max_length': 30}),
    'avida': (Avida, {'memory_size': 5000, 'num_creatures': 5}),
    'xenobots': (Xenobots, {'num_xenobots': 3, 'cells_per_xenobot': 50, 'world_size': 200}),
    'bff_brainfuck': (BFFSymbiosis, {'language': 'brainfuck', 'num_programs': 10, 'program_length': 50}),
    'bff_forth': (BFFSymbiosis, {'language': 'forth', 'num_programs': 10, 'program_length': 50}),
}

STEP_COUNTS = DEFAULT_STEP_COUNTS


def run_simulation_collect_all_metrics(sim_name: str, sim_class, config: Dict[str, Any], 
                                       steps: int) -> Dict[str, Any]:
    """Run simulation and collect all metrics"""
    try:
        sim = sim_class(config=config)
        sim.run(steps=steps, collect_metrics=True)
        
        metrics_summary = sim.get_metrics_summary()
        entropy_metrics = sim.metrics['entropy']
        computational_metrics = sim.metrics['computational']
        energy_metrics = sim.metrics['energy']
        
        return {
            'simulation': sim_name,
            'steps': steps,
            'summary': metrics_summary,
            'time_series': {
                'step': list(range(len(entropy_metrics['shannon_entropy']))),
                'shannon_entropy': [float(x) for x in entropy_metrics['shannon_entropy']],
                'high_order_entropy': [float(x) for x in entropy_metrics.get('high_order_entropy', [])],
                'cpu_time': [float(x) for x in computational_metrics['cpu_time']],
                'memory_mb': [float(x) for x in computational_metrics['memory_usage']],
                'step_time': [float(x) for x in computational_metrics['step_times']],
                'energy_joules': [float(x) for x in energy_metrics['estimated_joules']],
                'cpu_cycles': [float(x) for x in energy_metrics['cpu_cycles']],
            },
            'status': 'success'
        }
    except Exception as e:
        return {
            'simulation': sim_name,
            'steps': steps,
            'status': 'error',
            'error': str(e)
        }


def generate_data_files():
    """Generate comprehensive data files"""
    output_dir = Path('data/processed/metrics_data')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("=" * 70)
    print("Generating Comprehensive Metrics Data Files")
    print("=" * 70)
    
    all_results = {}
    
    for steps in STEP_COUNTS:
        print(f"\n{'=' * 70}")
        print(f"Running simulations at {steps} steps...")
        print(f"{'=' * 70}\n")
        
        step_results = []
        for sim_name, (sim_class, config) in SIMULATIONS.items():
            print(f"  [{sim_name}]", end=' ', flush=True)
            result = run_simulation_collect_all_metrics(sim_name, sim_class, config, steps)
            step_results.append(result)
            if result['status'] == 'success':
                print(f"✓")
            else:
                print(f"✗ {result.get('error', 'Unknown error')}")
        
        all_results[steps] = step_results
        
        # Save JSON for this step count
        json_file = output_dir / f'metrics_step_{steps}.json'
        with open(json_file, 'w') as f:
            json.dump(step_results, f, indent=2)
        print(f"\n  ✓ Saved: {json_file.name}")
        
        # Create CSV summary for this step count
        successful = [r for r in step_results if r['status'] == 'success']
        if successful:
            rows = []
            for r in successful:
                summary = r['summary']
                rows.append({
                    'simulation': r['simulation'],
                    'steps': r['steps'],
                    'total_cpu_time': summary.get('total_cpu_time', 0),
                    'avg_step_time': summary.get('avg_step_time', 0),
                    'max_memory_mb': summary.get('max_memory_mb', 0),
                    'total_energy_joules': summary.get('total_energy_joules', 0),
                    'avg_shannon_entropy': summary.get('avg_entropy', 0),
                    'final_shannon_entropy': summary.get('final_entropy', 0),
                    'avg_high_order_entropy': summary.get('avg_high_order_entropy', 0),
                    'final_high_order_entropy': summary.get('final_high_order_entropy', 0),
                })
            
            df = pd.DataFrame(rows)
            csv_file = output_dir / f'metrics_summary_step_{steps}.csv'
            df.to_csv(csv_file, index=False)
            print(f"  ✓ Saved: {csv_file.name}")
    
    # Create combined CSV with all step counts
    print(f"\n{'=' * 70}")
    print("Creating combined data files...")
    print(f"{'=' * 70}\n")
    
    all_rows = []
    for steps, step_results in all_results.items():
        for r in step_results:
            if r['status'] == 'success':
                summary = r['summary']
                all_rows.append({
                    'simulation': r['simulation'],
                    'steps': steps,
                    'total_cpu_time': summary.get('total_cpu_time', 0),
                    'avg_step_time': summary.get('avg_step_time', 0),
                    'max_memory_mb': summary.get('max_memory_mb', 0),
                    'total_energy_joules': summary.get('total_energy_joules', 0),
                    'avg_shannon_entropy': summary.get('avg_entropy', 0),
                    'final_shannon_entropy': summary.get('final_entropy', 0),
                    'avg_high_order_entropy': summary.get('avg_high_order_entropy', 0),
                    'final_high_order_entropy': summary.get('final_high_order_entropy', 0),
                })
    
    df_all = pd.DataFrame(all_rows)
    csv_all = output_dir / 'metrics_all_steps.csv'
    df_all.to_csv(csv_all, index=False)
    print(f"  ✓ Saved: {csv_all.name}")
    
    # Create time series CSV (sample every 10th point for file size)
    print("\nCreating time series data files...")
    time_series_rows = []
    for steps, step_results in all_results.items():
        for r in step_results:
            if r['status'] == 'success' and 'time_series' in r:
                ts = r['time_series']
                # Sample every 10th point to keep file size manageable
                sample_indices = list(range(0, len(ts['step']), max(1, len(ts['step']) // 100)))
                for idx in sample_indices:
                    time_series_rows.append({
                        'simulation': r['simulation'],
                        'steps': steps,
                        'step': ts['step'][idx],
                        'shannon_entropy': ts['shannon_entropy'][idx],
                        'high_order_entropy': ts.get('high_order_entropy', [0])[idx] if idx < len(ts.get('high_order_entropy', [])) else 0,
                        'cpu_time': ts['cpu_time'][idx],
                        'memory_mb': ts['memory_mb'][idx],
                        'step_time': ts['step_time'][idx],
                        'energy_joules': ts['energy_joules'][idx],
                    })
    
    df_ts = pd.DataFrame(time_series_rows)
    csv_ts = output_dir / 'metrics_timeseries.csv'
    df_ts.to_csv(csv_ts, index=False)
    print(f"  ✓ Saved: {csv_ts.name}")
    
    # Save complete JSON
    json_all = output_dir / 'metrics_all_data.json'
    with open(json_all, 'w') as f:
        json.dump(all_results, f, indent=2)
    print(f"  ✓ Saved: {json_all.name}")
    
    print(f"\n{'=' * 70}")
    print(f"All data files saved to: {output_dir}")
    print(f"{'=' * 70}\n")


if __name__ == '__main__':
    generate_data_files()
