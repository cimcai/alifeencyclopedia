# Results Guide - Where to Find Your Simulation Results

## Quick Start

After running experiments, results are saved in the following locations:

### Main Results Directory
```
data/processed/
```

### Result File Types

1. **Experiment Summaries** (JSON)
   - Location: `data/processed/experiment_summary_YYYYMMDD_HHMMSS.json`
   - Contains: Metrics summary for all simulations run
   - Format: JSON with simulation names as keys

2. **Parameter Sweep Results** (CSV)
   - Location: `data/processed/{simulation_name}_sweep_YYYYMMDD_HHMMSS.csv`
   - Contains: Parameter sweep data with all metrics
   - Format: CSV with columns for parameters and metrics

3. **Raw Simulation Data** (Optional)
   - Location: `data/raw/`
   - Contains: Raw state snapshots if saved

4. **Parameter Space Mappings** (Optional)
   - Location: `data/parameter_spaces/`
   - Contains: Processed parameter space analysis results

## Running Experiments

### Option 1: Run All Simulations from Config
```bash
python run_experiments.py --config configs/simulations.yaml --output data/processed
```

### Option 2: Run Single Simulation
```bash
python run_experiments.py --simulation conway_2d --steps 100
```

### Option 3: Run Parameter Sweep
```python
from run_experiments import run_parameter_sweep

results = run_parameter_sweep(
    'conway_2d',
    param_ranges={'density': [0.1, 0.2, 0.3, 0.4, 0.5]},
    steps=100
)
# Results saved to data/processed/
```

## Understanding Results

### Metrics Collected

Each simulation collects:

1. **Computational Metrics**
   - `total_cpu_time`: Total CPU time in seconds
   - `avg_step_time`: Average time per step
   - `max_memory_mb`: Peak memory usage

2. **Energy Metrics**
   - `total_energy_joules`: Estimated total energy consumption
   - `avg_energy_j`: Average energy per step

3. **Entropy Metrics**
   - `avg_entropy`: Average Shannon entropy
   - `final_entropy`: Entropy at final state

### Example Result Structure

```json
{
  "conway_2d": {
    "simulation": "conway_2d",
    "config": {"width": 50, "height": 50, "density": 0.3},
    "steps": 100,
    "metrics": {
      "total_steps": 100,
      "total_cpu_time": 0.1234,
      "avg_step_time": 0.0012,
      "max_memory_mb": 15.2,
      "total_energy_joules": 0.0005,
      "avg_entropy": 0.856,
      "final_entropy": 0.892
    }
  }
}
```

## Visualization

After running experiments, create visualizations:

```python
from analysis.visualization import SimulationPlotter
import pandas as pd

# Load results
results_df = pd.read_csv('data/processed/conway_2d_sweep_*.csv')

# Create visualizations
plotter = SimulationPlotter()
plotter.plot_parameter_space(
    data=results_df,
    x_param='density',
    y_param='width',
    metric='total_energy_j',
    save_path='data/processed/energy_heatmap.html'
)
```

## File Organization

```
data/
├── raw/                    # Raw simulation outputs
│   └── (timestamped files)
├── processed/              # Processed metrics
│   ├── experiment_summary_*.json
│   ├── {sim}_sweep_*.csv
│   └── visualizations/
└── parameter_spaces/       # Parameter space analysis
    └── (analysis results)
```

## Next Steps

1. **View Results**: Check `data/processed/` for JSON and CSV files
2. **Analyze**: Use parameter space analyzer for phase transitions
3. **Visualize**: Create plots using the visualization module
4. **Compare**: Use comparative metrics across simulations

