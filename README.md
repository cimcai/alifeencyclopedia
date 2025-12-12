# Artificial Life Encyclopedia

A comprehensive framework for running and analyzing major artificial life simulations with thermodynamic parameter space analysis.

## Overview

This project implements a suite of artificial life simulations including:
- **Conway's Game of Life** (2D and 3D variants)
- **Cellular Automata** (Rule 30, Rule 110, Langton's Loops, Wireworld)
- **Lenia** (Continuous cellular automaton)
- **Boids** (Flocking behavior)
- **Genetic Algorithms** (Evolutionary systems)
- **Tierra** (Digital evolution virtual machine)
- **Avida** (Advanced digital evolution platform)
- **Stringmol/P-Systems** (String rewriting systems)
- **BFF (BrainFuck Forever)** (Computational symbiosis in Brainfuck, Forth, SUBLEQ, Z80, and Intel 8080)
- **Xenobots** (Biological robot simulation)

Each simulation includes comprehensive metrics collection for:
- Computational load (CPU time, memory usage, complexity)
- Energy consumption estimation
- Entropy and information-theoretic measures (Shannon entropy, high-order entropy)
- Thermodynamic parameter space analysis

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### Run a single simulation:

```python
from simulations.conway import Conway2D

sim = Conway2D(config={'width': 50, 'height': 50, 'density': 0.3})
sim.run(steps=100, collect_metrics=True)
metrics = sim.get_metrics_summary()
print(metrics)
```

### Generate snapshots:

```bash
python generate_snapshots.py  # Creates snapshots at 50 and 500 steps
```

### Generate comprehensive metrics report:

```bash
python generate_metrics_report.py  # Creates report with plots at 5, 50, 500, 5000 steps
```

### Analyze high-order entropy:

```bash
python analyze_high_order_entropy.py  # Analyzes high-order entropy across step counts
```

## Project Structure

```
alifeencylopedia/
├── simulations/          # Simulation implementations
│   ├── conway/          # Conway's Game of Life
│   ├── cellular_automata/  # CA simulations
│   ├── boids/           # Flocking simulation
│   ├── genetic_algorithms/  # GA framework
│   ├── tierra/          # Tierra VM
│   └── symbiosis/       # BFF symbiosis
├── analysis/            # Analysis tools
│   ├── metrics/         # Metric computation
│   ├── thermodynamics/  # Parameter space analysis
│   └── visualization/   # Plotting tools
├── configs/             # Configuration files
├── data/                # Data storage
└── docs/                # Documentation
```

## Results and Reports

### Comprehensive Metrics Report
**[Metrics Report with Plots](data/processed/metrics_report/METRICS_REPORT.md)** - Complete analysis with plots showing:
- Shannon entropy and high-order entropy across all simulations
- Computational cost (CPU time, memory usage)
- Energy consumption
- Comparisons across step counts (5, 50, 500, 5000 steps)
- Time series evolution

### Visualizations
- **Snapshots Gallery**: [data/processed/snapshots/gallery.html](data/processed/snapshots/gallery.html) - Visual snapshots of all simulations at 50 and 500 steps

## Documentation

- [Simulation Guide](docs/simulations.md) - How to use each simulation
- [Citations](docs/citations.md) - References for each simulation class
- [BFF References](docs/bff_references.md) - Extended Brainfuck specification
- [Xenobots References](docs/xenobots_references.md) - Implementation notes

## Citation

For citations of the original work behind each simulation class, see [docs/citations.md](docs/citations.md).
