# Computational Life Metrics Report

Generated: 2025-12-12 02:15:55

This report presents comprehensive metrics analysis across all artificial life simulations at multiple step counts (5, 50, 500, 5000 steps).

## Overview

We analyze 14 different computational life forms across 4 different step counts, measuring:
- **Entropy**: Shannon entropy and high-order entropy (captures information from relations between tokens)
- **Computational Cost**: CPU time and memory usage
- **Energy Consumption**: Estimated energy usage

## Metrics Plots

### Shannon Entropy

Shannon entropy measures the information content of simulation states.

![Shannon Entropy Comparison](shannon_entropy_comparison.png)

### High-Order Entropy

High-order entropy = Shannon entropy - normalized Kolmogorov complexity. This metric captures information that can only be explained by relations between different characters/tokens, factoring out information from i.i.d. sampling.

**Understanding Normalized Kolmogorov Complexity:**

- **Kolmogorov Complexity** K(x) of a string x is the length of the shortest program that can produce x. It measures the "true" information content needed to describe the data.
- **Normalized Kolmogorov Complexity** = K(x) / n, where n is the length of x. This gives complexity per symbol/byte.
  - For random data: normalized KC ≈ 8 bits/byte (incompressible)
  - For structured data: normalized KC < 8 bits/byte (compressible patterns)
  - For highly structured data: normalized KC << 8 bits/byte (very compressible)

**High-Order Entropy Interpretation:**

- **Positive values**: The data contains relationships/structure beyond what you'd expect from independent random sampling
- **Near zero**: The data's structure can be explained by simple patterns (normalized KC ≈ Shannon entropy)
- **Negative values**: The data is highly compressible (normalized KC > Shannon entropy), meaning it has very simple patterns

This metric helps identify computational life forms that exhibit complex, non-random relationships between their components.

Reference: "Computational Life: How Well-formed, Self-replicating Programs Emerge from Simple Interaction" (arXiv:2406.19108)

![High-Order Entropy Comparison](high_order_entropy_comparison.png)

### Computational Cost

Total CPU time required for each simulation across different step counts.

![Computational Cost](computational_cost_comparison.png)

### Energy Consumption

Estimated energy consumption (in Joules) for each simulation.

![Energy Consumption](energy_consumption_comparison.png)

### Memory Usage

Maximum memory usage during simulation execution.

![Memory Usage](memory_usage_comparison.png)

### Shannon vs High-Order Entropy

Relationship between Shannon entropy and high-order entropy at 5000 steps.

![Shannon vs High-Order Entropy](shannon_vs_high_order_entropy.png)

### High-Order Entropy Evolution

Time series showing how high-order entropy evolves over time for selected simulations.

![High-Order Entropy Time Series](high_order_entropy_timeseries.png)

## Summary Statistics

### By Step Count


#### 5 Steps

- **Average Shannon Entropy**: 2.9754 bits (std: 2.5760)
- **Average High-Order Entropy**: -0.0536 bits (std: 0.2005)
- **Total CPU Time**: 1.7960 seconds
- **Total Energy**: 0.005388 Joules
- **Max Memory**: 0.47 MB


#### 50 Steps

- **Average Shannon Entropy**: 2.6188 bits (std: 2.1615)
- **Average High-Order Entropy**: -0.0622 bits (std: 0.1637)
- **Total CPU Time**: 11.9144 seconds
- **Total Energy**: 0.035743 Joules
- **Max Memory**: 0.50 MB


#### 500 Steps

- **Average Shannon Entropy**: 2.3195 bits (std: 1.8713)
- **Average High-Order Entropy**: -0.0364 bits (std: 0.0874)
- **Total CPU Time**: 56.4043 seconds
- **Total Energy**: 0.169213 Joules
- **Max Memory**: 0.42 MB


#### 5000 Steps

- **Average Shannon Entropy**: 1.8801 bits (std: 1.8282)
- **Average High-Order Entropy**: -0.3458 bits (std: 1.2208)
- **Total CPU Time**: 139.8069 seconds
- **Total Energy**: 0.419421 Joules
- **Max Memory**: 12.58 MB


## Top Simulations by Metric

### Highest Shannon Entropy (5000 steps)
- **lenia**: 5.6322 bits
- **bff_forth**: 4.3422 bits
- **avida**: 3.9971 bits
- **xenobots**: 3.0429 bits
- **wireworld**: 1.9834 bits

### Highest High-Order Entropy (5000 steps)
- **conway_2d**: 0.0000 bits
- **rule30**: 0.0000 bits
- **rule110**: 0.0000 bits
- **langton_loops**: 0.0000 bits
- **wireworld**: 0.0000 bits

### Most Computationally Expensive (5000 steps)
- **xenobots**: 78.4432 seconds
- **bff_brainfuck**: 35.4042 seconds
- **bff_forth**: 22.6275 seconds
- **genetic_algorithm**: 1.0645 seconds
- **conway_3d**: 0.6253 seconds

## Data Files

Complete data is available in:
- `metrics_all_steps.csv` - Summary metrics for all simulations and step counts
- `metrics_timeseries.csv` - Time series data (sampled)
- `metrics_all_data.json` - Complete dataset with full time series

## Notes

- High-order entropy can be negative when data is highly compressible (normalized Kolmogorov complexity > Shannon entropy)
- Computational cost scales approximately linearly with step count for most simulations
- Energy estimates are rough approximations based on CPU time and assumed power consumption
- Some simulations (boids, tierra at 5000 steps) may fail due to implementation bugs
