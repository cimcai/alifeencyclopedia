#!/usr/bin/env python3
"""Generate comprehensive results and visualizations for all simulations"""

import sys
sys.path.insert(0, '.')

import json
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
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

# Import analysis tools
from analysis.visualization import SimulationPlotter
from analysis.thermodynamics import ParameterSpaceAnalyzer

SIMULATIONS = {
    'conway_2d': (Conway2D, {'width': 50, 'height': 50, 'density': 0.3}),
    'conway_3d': (Conway3D, {'width': 20, 'height': 20, 'depth': 20, 'density': 0.2}),
    'rule30': (Rule30, {'width': 100, 'density': 0.5}),
    'rule110': (Rule110, {'width': 100, 'density': 0.5}),
    'langton_loops': (LangtonLoops, {'width': 50, 'height': 50}),
    'wireworld': (Wireworld, {'width': 50, 'height': 50, 'num_electrons': 3}),
    'boids': (Boids, {'num_boids': 30, 'width': 400, 'height': 300}),
    'genetic_algorithm': (GeneticAlgorithm, {'population_size': 30, 'genome_length': 15}),
    'tierra': (Tierra, {'memory_size': 5000, 'num_creatures': 5}),
    'lenia': (Lenia, {'width': 50, 'height': 50}),
    'stringmol': (Stringmol, {'num_strings': 15, 'max_length': 30}),
    'avida': (Avida, {'memory_size': 5000, 'num_creatures': 5}),
    'xenobots': (Xenobots, {'num_xenobots': 3, 'cells_per_xenobot': 50, 'world_size': 200}),
    'bff_brainfuck': (BFFSymbiosis, {'language': 'brainfuck', 'num_programs': 10, 'max_code_length': 50}),
    'bff_forth': (BFFSymbiosis, {'language': 'forth', 'num_programs': 10, 'max_code_length': 50}),
    'bff_subleq': (BFFSymbiosis, {'language': 'subleq', 'num_programs': 10, 'max_code_length': 30}),
    'bff_z80': (BFFSymbiosis, {'language': 'z80', 'num_programs': 10, 'max_code_length': 50}),
    'bff_8080': (BFFSymbiosis, {'language': '8080', 'num_programs': 10, 'max_code_length': 50}),
    'bff_symbiosis': (BFFSymbiosis, {'language': 'brainfuck', 'num_programs': 10}),
}

def run_all_simulations(steps: int = 100):
    """Run all simulations and collect results"""
    results = {}
    output_dir = Path('data/processed')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    print("=" * 70)
    print("Running All Simulations")
    print("=" * 70)
    
    for sim_name, (sim_class, config) in SIMULATIONS.items():
        try:
            print(f"\n[{sim_name}] Running...", end=' ', flush=True)
            sim = sim_class(config=config)
            sim.run(steps=steps, collect_metrics=True)
            
            metrics = sim.get_metrics_summary()
            state = sim.get_state()
            
            results[sim_name] = {
                'config': config,
                'metrics': metrics,
                'state_summary': {
                    'type': type(state).__name__,
                    'keys': list(state.keys()) if isinstance(state, dict) else 'non-dict'
                },
                'status': 'success'
            }
            
            print(f"✓ (Steps: {metrics.get('total_steps', 0)}, "
                  f"CPU: {metrics.get('total_cpu_time', 0):.4f}s, "
                  f"Entropy: {metrics.get('avg_entropy', 0):.4f})")
            
        except Exception as e:
            print(f"✗ Error: {e}")
            results[sim_name] = {
                'status': 'error',
                'error': str(e)
            }
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_file = output_dir / f"all_simulations_{timestamp}.json"
    
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\n{'=' * 70}")
    print(f"Results saved to: {results_file}")
    print(f"{'=' * 70}\n")
    
    return results, results_file

def create_summary_dataframe(results: Dict[str, Any]) -> pd.DataFrame:
    """Create a summary DataFrame from results"""
    rows = []
    
    for sim_name, data in results.items():
        if data.get('status') == 'success':
            metrics = data.get('metrics', {})
            rows.append({
                'simulation': sim_name,
                'total_steps': metrics.get('total_steps', 0),
                'total_cpu_time': metrics.get('total_cpu_time', 0),
                'avg_step_time': metrics.get('avg_step_time', 0),
                'max_memory_mb': metrics.get('max_memory_mb', 0),
                'total_energy_joules': metrics.get('total_energy_joules', 0),
                'avg_entropy': metrics.get('avg_entropy', 0),
                'final_entropy': metrics.get('final_entropy', 0),
            })
        else:
            rows.append({
                'simulation': sim_name,
                'total_steps': 0,
                'total_cpu_time': 0,
                'avg_step_time': 0,
                'max_memory_mb': 0,
                'total_energy_joules': 0,
                'avg_entropy': 0,
                'final_entropy': 0,
            })
    
    return pd.DataFrame(rows)

def generate_visualizations(results: Dict[str, Any], output_dir: Path):
    """Generate visualizations from results"""
    plotter = SimulationPlotter()
    vis_dir = output_dir / 'visualizations'
    vis_dir.mkdir(exist_ok=True)
    
    print("Generating visualizations...")
    
    # Create summary DataFrame
    df = create_summary_dataframe(results)
    
    # Save CSV
    csv_file = output_dir / 'simulation_summary.csv'
    df.to_csv(csv_file, index=False)
    print(f"  ✓ Saved CSV: {csv_file}")
    
    # Comparative metrics plot
    try:
        results_dict = {}
        for sim_name, data in results.items():
            if data.get('status') == 'success':
                results_dict[sim_name] = data.get('metrics', {})
        
        plotter.plot_comparative_metrics(
            results_dict=results_dict,
            metric_name='total_energy_joules',
            title='Energy Consumption Comparison',
            save_path=str(vis_dir / 'energy_comparison.png')
        )
        print(f"  ✓ Saved: energy_comparison.png")
        
        plotter.plot_comparative_metrics(
            results_dict=results_dict,
            metric_name='avg_entropy',
            title='Entropy Comparison',
            save_path=str(vis_dir / 'entropy_comparison.png')
        )
        print(f"  ✓ Saved: entropy_comparison.png")
        
        plotter.plot_comparative_metrics(
            results_dict=results_dict,
            metric_name='total_cpu_time',
            title='Computational Time Comparison',
            save_path=str(vis_dir / 'cpu_time_comparison.png')
        )
        print(f"  ✓ Saved: cpu_time_comparison.png")
    except Exception as e:
        print(f"  ✗ Visualization error: {e}")
    
    return df, csv_file

def create_results_report(results: Dict[str, Any], df: pd.DataFrame, output_dir: Path):
    """Create a comprehensive results report"""
    report_file = output_dir / 'RESULTS_REPORT.md'
    
    successful = [k for k, v in results.items() if v.get('status') == 'success']
    failed = [k for k, v in results.items() if v.get('status') != 'success']
    
    with open(report_file, 'w') as f:
        f.write("# Simulation Results Report\n\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write("## Summary\n\n")
        f.write(f"- **Total Simulations**: {len(results)}\n")
        f.write(f"- **Successful**: {len(successful)}\n")
        f.write(f"- **Failed**: {len(failed)}\n\n")
        
        f.write("## Results Table\n\n")
        # Use HTML table instead of markdown if tabulate not available
        try:
            f.write(df.to_markdown(index=False))
        except:
            f.write(df.to_html(index=False))
        f.write("\n\n")
        
        f.write("## Detailed Results\n\n")
        for sim_name, data in results.items():
            f.write(f"### {sim_name}\n\n")
            if data.get('status') == 'success':
                metrics = data.get('metrics', {})
                f.write("**Metrics:**\n")
                f.write(f"- Total Steps: {metrics.get('total_steps', 0)}\n")
                f.write(f"- CPU Time: {metrics.get('total_cpu_time', 0):.4f}s\n")
                f.write(f"- Avg Step Time: {metrics.get('avg_step_time', 0):.6f}s\n")
                f.write(f"- Max Memory: {metrics.get('max_memory_mb', 0):.2f} MB\n")
                f.write(f"- Total Energy: {metrics.get('total_energy_joules', 0):.6f} J\n")
                f.write(f"- Avg Entropy: {metrics.get('avg_entropy', 0):.4f}\n")
                f.write(f"- Final Entropy: {metrics.get('final_entropy', 0):.4f}\n")
            else:
                f.write(f"**Status**: Error\n")
                f.write(f"**Error**: {data.get('error', 'Unknown error')}\n")
            f.write("\n")
        
        f.write("## Files Generated\n\n")
        f.write("- `simulation_summary.csv` - Summary data in CSV format\n")
        f.write("- `visualizations/energy_comparison.png` - Energy consumption comparison\n")
        f.write("- `visualizations/entropy_comparison.png` - Entropy comparison\n")
        f.write("- `visualizations/cpu_time_comparison.png` - CPU time comparison\n")
        f.write("- `all_simulations_*.json` - Complete results in JSON format\n\n")
    
    print(f"  ✓ Saved report: {report_file}")
    return report_file

def main():
    """Main function"""
    steps = 100
    if len(sys.argv) > 1:
        steps = int(sys.argv[1])
    
    output_dir = Path('data/processed')
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Run all simulations
    results, results_file = run_all_simulations(steps=steps)
    
    # Generate visualizations
    df, csv_file = generate_visualizations(results, output_dir)
    
    # Create report
    report_file = create_results_report(results, df, output_dir)
    
    print("\n" + "=" * 70)
    print("Results Summary")
    print("=" * 70)
    print(f"\n📊 Summary CSV: {csv_file}")
    print(f"📄 Full Report: {report_file}")
    print(f"📈 Visualizations: {output_dir / 'visualizations'}")
    print(f"💾 JSON Data: {results_file}")
    print("\n" + "=" * 70)

if __name__ == '__main__':
    main()

