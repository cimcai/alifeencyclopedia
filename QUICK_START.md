# Quick Start Guide - Running Experiments

## Prerequisites

Install required packages:
```bash
pip install numpy scipy matplotlib plotly psutil pyyaml pandas scikit-learn h5py
```

Or use the requirements file:
```bash
pip install -r requirements.txt
```

## Running Experiments

### 1. Run All Simulations

```bash
python run_experiments.py --config configs/simulations.yaml --output data/processed
```

This will:
- Run all configured simulations
- Perform parameter sweeps
- Save results to `data/processed/`

### 2. Run Single Simulation

```bash
python run_experiments.py --simulation conway_2d --steps 100
```

### 3. Run with Custom Config

```bash
python run_experiments.py --config my_config.yaml --output my_results/
```

## Where to Find Results

### Main Results Location
```
data/processed/
```

### Result Files

1. **Summary File** (JSON)
   - `experiment_summary_YYYYMMDD_HHMMSS.json`
   - Contains metrics for all simulations

2. **Parameter Sweep Files** (CSV)
   - `{simulation_name}_sweep_YYYYMMDD_HHMMSS.csv`
   - Contains parameter sweep data

### Viewing Results

#### Command Line
```bash
# View JSON summary
cat data/processed/experiment_summary_*.json | python -m json.tool

# View CSV data
head -20 data/processed/conway_2d_sweep_*.csv
```

#### Python
```python
import pandas as pd
import json

# Load CSV
df = pd.read_csv('data/processed/conway_2d_sweep_20251211_213501.csv')
print(df.head())
print(df.describe())

# Load JSON
with open('data/processed/experiment_summary_20251211_213500.json') as f:
    results = json.load(f)
    for sim_name, data in results.items():
        print(f"{sim_name}: {data['metrics']}")
```

## Example Workflow

1. **Run experiments:**
   ```bash
   python run_experiments.py --config configs/simulations.yaml
   ```

2. **Check results:**
   ```bash
   ls -lh data/processed/
   ```

3. **Analyze parameter space:**
   ```python
   from analysis.thermodynamics import ParameterSpaceAnalyzer
   import pandas as pd
   
   analyzer = ParameterSpaceAnalyzer()
   df = pd.read_csv('data/processed/conway_2d_sweep_*.csv')
   
   # Find phase transitions
   transitions = analyzer.find_phase_transitions(
       df, 'density', 'final_entropy'
   )
   print(f"Phase transitions at: {transitions}")
   ```

4. **Create visualizations:**
   ```python
   from analysis.visualization import SimulationPlotter
   
   plotter = SimulationPlotter()
   plotter.plot_parameter_space(
       data=df,
       x_param='density',
       y_param='width',
       metric='total_energy_j',
       save_path='data/processed/energy_heatmap.html'
   )
   ```

## Troubleshooting

### Missing Dependencies
If you get import errors, install missing packages:
```bash
pip install <package_name>
```

### Memory Issues
For large simulations, reduce grid sizes or number of steps in config files.

### Long Running Times
Parameter sweeps can take time. Check progress in the terminal output.

## Next Steps

- See `RESULTS_GUIDE.md` for detailed results documentation
- See `docs/` for simulation-specific documentation
- Check `configs/simulations.yaml` for configuration options

