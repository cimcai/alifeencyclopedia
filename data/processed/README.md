# Processed Results Directory

This directory contains processed simulation results and metrics.

## File Naming Convention

- `experiment_summary_YYYYMMDD_HHMMSS.json` - Summary of all simulations run
- `{simulation_name}_sweep_YYYYMMDD_HHMMSS.csv` - Parameter sweep results
- `visualizations/` - Generated plots and visualizations

## Example Files

After running experiments, you'll see files like:

```
experiment_summary_20251211_213500.json
conway_2d_sweep_20251211_213501.csv
boids_sweep_20251211_213502.csv
lenia_sweep_20251211_213503.csv
```

## Viewing Results

### JSON Files
```bash
cat experiment_summary_*.json | python -m json.tool
```

### CSV Files
```bash
# View in terminal
head -20 conway_2d_sweep_*.csv

# Or open in spreadsheet application
open conway_2d_sweep_*.csv
```

### Python Analysis
```python
import pandas as pd
import json

# Load CSV
df = pd.read_csv('conway_2d_sweep_20251211_213501.csv')
print(df.describe())

# Load JSON
with open('experiment_summary_20251211_213500.json') as f:
    results = json.load(f)
    print(results.keys())
```

