# Computational Life Metrics Report

Generated: 2025-12-11 23:20:48

This report presents comprehensive metrics analysis across all artificial life simulations at multiple step counts (5, 50, 500, 5000 steps).

## Overview

We analyze 14 different computational life forms across 4 different step counts, measuring:
- **Entropy**: Shannon entropy and high-order entropy (captures information from relations between tokens)
- **Computational Cost**: CPU time and memory usage
- **Energy Consumption**: Estimated energy usage

## Metrics Plots

### Shannon Entropy

Shannon entropy measures the information content of simulation states.

![Shannon Entropy Comparison](data/processed/metrics_report/shannon_entropy_comparison.png)

### High-Order Entropy

High-order entropy = Shannon entropy - normalized Kolmogorov complexity. This metric captures information that can only be explained by relations between different characters/tokens, factoring out information from i.i.d. sampling.

Reference: "Computational Life: How Well-formed, Self-replicating Programs Emerge from Simple Interaction" (arXiv:2406.19108)

![High-Order Entropy Comparison](data/processed/metrics_report/high_order_entropy_comparison.png)

### Computational Cost

Total CPU time required for each simulation across different step counts.

![Computational Cost](data/processed/metrics_report/computational_cost_comparison.png)

### Energy Consumption

Estimated energy consumption (in Joules) for each simulation.

![Energy Consumption](data/processed/metrics_report/energy_consumption_comparison.png)

### Memory Usage

Maximum memory usage during simulation execution.

![Memory Usage](data/processed/metrics_report/memory_usage_comparison.png)

### Shannon vs High-Order Entropy

Relationship between Shannon entropy and high-order entropy at 5000 steps.

![Shannon vs High-Order Entropy](data/processed/metrics_report/shannon_vs_high_order_entropy.png)

### High-Order Entropy Evolution

Time series showing how high-order entropy evolves over time for selected simulations.

![High-Order Entropy Time Series](data/processed/metrics_report/high_order_entropy_timeseries.png)

## Summary Statistics

### By Step Count


#### 5 Steps

- **Average Shannon Entropy**: 3.1405 bits (std: 2.8213)
- **Average High-Order Entropy**: -0.0576 bits (std: 0.2156)
- **Total CPU Time**: 1.3074 seconds
- **Total Energy**: 0.003922 Joules
- **Max Memory**: 0.47 MB


#### 50 Steps

- **Average Shannon Entropy**: 2.6062 bits (std: 2.1415)
- **Average High-Order Entropy**: -0.0643 bits (std: 0.1665)
- **Total CPU Time**: 9.0132 seconds
- **Total Energy**: 0.027040 Joules
- **Max Memory**: 1.02 MB


#### 500 Steps

- **Average Shannon Entropy**: 2.3430 bits (std: 1.8807)
- **Average High-Order Entropy**: -0.0374 bits (std: 0.0907)
- **Total CPU Time**: 51.5272 seconds
- **Total Energy**: 0.154581 Joules
- **Max Memory**: 0.42 MB


#### 5000 Steps

- **Average Shannon Entropy**: 1.8773 bits (std: 1.8301)
- **Average High-Order Entropy**: -0.3437 bits (std: 1.2255)
- **Total CPU Time**: 130.9721 seconds
- **Total Energy**: 0.392916 Joules
- **Max Memory**: 50.42 MB


## Top Simulations by Metric

### Highest Shannon Entropy (5000 steps)
- **lenia**: 5.6318 bits
- **bff_forth**: 4.3616 bits
- **avida**: 3.9985 bits
- **xenobots**: 3.0447 bits
- **wireworld**: 1.9832 bits

### Highest High-Order Entropy (5000 steps)
- **conway_2d**: 0.0000 bits
- **conway_3d**: 0.0000 bits
- **rule30**: 0.0000 bits
- **rule110**: 0.0000 bits
- **langton_loops**: 0.0000 bits

### Most Computationally Expensive (5000 steps)
- **xenobots**: 76.6715 seconds
- **bff_brainfuck**: 28.3500 seconds
- **bff_forth**: 22.7666 seconds
- **genetic_algorithm**: 1.0505 seconds
- **conway_3d**: 0.5964 seconds

## Data Files

Complete data is available in:
- [metrics_all_steps.csv](data/processed/metrics_data/metrics_all_steps.csv) - Summary metrics for all simulations and step counts
- [metrics_timeseries.csv](data/processed/metrics_data/metrics_timeseries.csv) - Time series data (sampled)
- [metrics_all_data.json](data/processed/metrics_data/metrics_all_data.json) - Complete dataset with full time series

## Notes

- High-order entropy can be negative when data is highly compressible (normalized Kolmogorov complexity > Shannon entropy)
- Computational cost scales approximately linearly with step count for most simulations
- Energy estimates are rough approximations based on CPU time and assumed power consumption
- Some simulations (boids, tierra at 5000 steps) may fail due to implementation bugs
