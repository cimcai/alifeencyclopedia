"""Main experiment runner for batch processing and parameter sweeps"""

import argparse
import json
import yaml
from pathlib import Path
from typing import Dict, Any, List
import pandas as pd
import numpy as np
from datetime import datetime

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
from analysis.thermodynamics import ParameterSpaceAnalyzer
from analysis.visualization import SimulationPlotter
from configs import load_config, get_simulation_config


SIMULATION_CLASSES = {
    'conway_2d': Conway2D,
    'conway_3d': Conway3D,
    'rule30': Rule30,
    'rule110': Rule110,
    'langton_loops': LangtonLoops,
    'wireworld': Wireworld,
    'boids': Boids,
    'genetic_algorithm': GeneticAlgorithm,
    'tierra': Tierra,
    'bff_symbiosis': BFFSymbiosis,
    'lenia': Lenia,
    'stringmol': Stringmol,
    'avida': Avida,
    'xenobots': Xenobots
}


def run_single_simulation(sim_name: str, config: Dict[str, Any], 
                          steps: int = 100) -> Dict[str, Any]:
    """
    Run a single simulation
    
    Args:
        sim_name: Name of simulation
        config: Configuration dictionary
        steps: Number of steps to run
    
    Returns:
        Dictionary with results and metrics
    """
    if sim_name not in SIMULATION_CLASSES:
        raise ValueError(f"Unknown simulation: {sim_name}")
    
    sim_class = SIMULATION_CLASSES[sim_name]
    sim = sim_class(config=config)
    
    sim.run(steps=steps, collect_metrics=True)
    
    metrics_summary = sim.get_metrics_summary()
    state = sim.get_state()
    
    return {
        'simulation': sim_name,
        'config': config,
        'steps': steps,
        'metrics': metrics_summary,
        'final_state': str(type(state))  # Store type info, not full state
    }


def run_parameter_sweep(sim_name: str, param_ranges: Dict[str, List[float]],
                        steps: int = 100, output_dir: str = 'data/processed') -> pd.DataFrame:
    """
    Run parameter sweep
    
    Args:
        sim_name: Name of simulation
        param_ranges: Dictionary mapping parameter names to value lists
        steps: Number of steps per simulation
        output_dir: Directory to save results
    
    Returns:
        DataFrame with results
    """
    if sim_name not in SIMULATION_CLASSES:
        raise ValueError(f"Unknown simulation: {sim_name}")
    
    sim_class = SIMULATION_CLASSES[sim_name]
    analyzer = ParameterSpaceAnalyzer()
    
    results = analyzer.parameter_sweep(
        simulation_class=sim_class,
        param_ranges=param_ranges,
        steps=steps,
        collect_metrics=True
    )
    
    # Save results
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = Path(output_dir) / f"{sim_name}_sweep_{timestamp}.csv"
    results.to_csv(output_path, index=False)
    
    print(f"Saved results to {output_path}")
    
    return results


def run_experiment_from_config(config_path: str, output_dir: str = 'data/processed'):
    """
    Run experiment from configuration file
    
    Args:
        config_path: Path to configuration YAML file
        output_dir: Directory to save results
    """
    config = load_config(config_path)
    
    # Run individual simulations
    results = {}
    for sim_name in SIMULATION_CLASSES.keys():
        if sim_name in config:
            sim_config = get_simulation_config(config, sim_name)
            print(f"Running {sim_name}...")
            
            try:
                result = run_single_simulation(sim_name, sim_config, steps=100)
                results[sim_name] = result['metrics']
                print(f"  Completed {sim_name}")
            except Exception as e:
                print(f"  Error running {sim_name}: {e}")
    
    # Run parameter sweeps if configured
    if 'parameter_sweeps' in config:
        for sweep_name, sweep_config in config['parameter_sweeps'].items():
            sim_name = sweep_config['simulation']
            param_ranges = sweep_config['parameters']
            steps = sweep_config.get('steps', 100)
            
            print(f"Running parameter sweep: {sweep_name}...")
            try:
                results_df = run_parameter_sweep(
                    sim_name, param_ranges, steps, output_dir
                )
                print(f"  Completed {sweep_name}: {len(results_df)} configurations")
            except Exception as e:
                print(f"  Error running {sweep_name}: {e}")
    
    # Save summary
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    summary_path = Path(output_dir) / f"experiment_summary_{timestamp}.json"
    
    with open(summary_path, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    print(f"\nExperiment summary saved to {summary_path}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Run artificial life experiments')
    parser.add_argument('--config', type=str, default='configs/simulations.yaml',
                       help='Path to configuration file')
    parser.add_argument('--output', type=str, default='data/processed',
                       help='Output directory for results')
    parser.add_argument('--simulation', type=str, default=None,
                       help='Run specific simulation only')
    parser.add_argument('--steps', type=int, default=100,
                       help='Number of simulation steps')
    
    args = parser.parse_args()
    
    if args.simulation:
        # Run single simulation
        config = load_config(args.config)
        sim_config = get_simulation_config(config, args.simulation)
        result = run_single_simulation(args.simulation, sim_config, args.steps)
        print(json.dumps(result, indent=2, default=str))
    else:
        # Run full experiment
        run_experiment_from_config(args.config, args.output)


if __name__ == '__main__':
    main()

