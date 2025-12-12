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
- Entropy and information-theoretic measures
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

### Run experiments from configuration:

```bash
python run_experiments.py --config configs/simulations.yaml
```

### Run parameter sweeps:

```python
from run_experiments import run_parameter_sweep

results = run_parameter_sweep(
    'conway_2d',
    param_ranges={'density': [0.1, 0.2, 0.3, 0.4, 0.5]},
    steps=100
)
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

## Documentation

See the [docs/](docs/) directory for detailed documentation on:
- [Simulation Guide](docs/simulations.md)
- [Metrics and Analysis](docs/metrics.md)
- [Parameter Space Analysis](docs/parameter_space.md)
- [Visualization Guide](docs/visualization.md)

## Sections

### 1. Seminar
Materials and resources related to seminars can be found in the [`seminar/`](./seminar/) folder.

### 2. General Bibliographies
General bibliography resources are located in the [`bibliographies/`](./bibliographies/) folder.

### 3. Encyclopedia Content
Main encyclopedia entries and content are organized in the root directory and throughout the repository.

## License

[Add your license here]

## Citation

For citations of the original work behind each simulation class, see [docs/citations.md](docs/citations.md).
