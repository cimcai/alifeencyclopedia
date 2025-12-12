# Parameter Space Analysis

## Overview

The parameter space analyzer maps computational load, energy consumption, and entropy measures across different simulation parameters to identify thermodynamic relationships and phase transitions.

## Parameter Sweeps

Run parameter sweeps to explore the parameter space:

```python
from analysis.thermodynamics import ParameterSpaceAnalyzer
from simulations.conway import Conway2D

analyzer = ParameterSpaceAnalyzer()
results = analyzer.parameter_sweep(
    simulation_class=Conway2D,
    param_ranges={
        'density': [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9],
        'width': [20, 30, 40, 50]
    },
    steps=100
)
```

## Phase Transitions

Identify phase transitions in parameter space:

```python
transitions = analyzer.find_phase_transitions(
    data=results,
    param_col='density',
    metric_col='final_entropy'
)
```

## Parameter Space Mapping

Create 2D parameter space maps:

```python
X, Y, Z = analyzer.map_parameter_space(
    data=results,
    x_param='density',
    y_param='width',
    metric='total_energy_j',
    resolution=50
)
```

## Critical Points

Find critical points (minima, maxima, saddle points):

```python
critical_points = analyzer.find_critical_points(
    data=results,
    param_cols=['density', 'width'],
    metric_col='total_energy_j'
)
```

## Trade-off Analysis

Analyze trade-offs between metrics:

```python
tradeoff = analyzer.analyze_tradeoffs(
    data=results,
    metric1='total_energy_j',
    metric2='final_entropy'
)
```

## Entropy Production

Calculate entropy production rates:

```python
entropy_prod = analyzer.calculate_entropy_production(
    data=results,
    param_col='density',
    entropy_col='final_entropy'
)
```

