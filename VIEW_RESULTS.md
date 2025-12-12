# How to View Your Results

## Quick Access

All results are in: **`data/processed/`**

## Main Files

### 1. **RESULTS_REPORT.md** - Comprehensive Report
   - Location: `data/processed/RESULTS_REPORT.md`
   - Contains: Full summary with all metrics for each simulation
   - Format: Markdown with tables and detailed metrics

### 2. **simulation_summary.csv** - Data Summary
   - Location: `data/processed/simulation_summary.csv`
   - Contains: All metrics in CSV format for easy analysis
   - Can be opened in Excel, Google Sheets, or Python

### 3. **Visualizations** - Comparison Charts
   - Location: `data/processed/visualizations/`
   - Files:
     - `energy_comparison.png` - Energy consumption across simulations
     - `entropy_comparison.png` - Entropy comparison
     - `cpu_time_comparison.png` - Computational time comparison

### 4. **JSON Data** - Complete Results
   - Location: `data/processed/all_simulations_*.json`
   - Contains: Complete results with all details
   - Format: JSON for programmatic access

## Viewing Results

### Command Line

```bash
# View the report
cat data/processed/RESULTS_REPORT.md

# View CSV summary
head -20 data/processed/simulation_summary.csv

# View visualizations
open data/processed/visualizations/*.png
```

### Python

```python
import pandas as pd
import json

# Load CSV
df = pd.read_csv('data/processed/simulation_summary.csv')
print(df.describe())

# Load JSON
with open('data/processed/all_simulations_*.json') as f:
    results = json.load(f)
    print(results.keys())
```

### Excel/Sheets

Simply open `data/processed/simulation_summary.csv` in your spreadsheet application.

## What Each Metric Means

- **total_steps**: Number of simulation steps executed
- **total_cpu_time**: Total CPU time in seconds
- **avg_step_time**: Average time per step
- **max_memory_mb**: Peak memory usage in megabytes
- **total_energy_joules**: Estimated total energy consumption
- **avg_entropy**: Average Shannon entropy over simulation
- **final_entropy**: Entropy at final state

## Regenerating Results

To regenerate results with different parameters:

```bash
python generate_results.py [steps]
```

Example:
```bash
python generate_results.py 100  # Run 100 steps per simulation
```

## Next Steps

1. **Review the report**: `data/processed/RESULTS_REPORT.md`
2. **Check visualizations**: `data/processed/visualizations/`
3. **Analyze data**: Use the CSV file for further analysis
4. **Compare simulations**: Use the comparative visualizations

