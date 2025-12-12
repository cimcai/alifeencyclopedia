# Simulation Documentation

## Conway's Game of Life

### 2D Conway's Game of Life

The classic 2D cellular automaton with rules:
- Live cells with 2-3 neighbors survive
- Dead cells with exactly 3 neighbors become alive
- All other cells die or stay dead

**Configuration:**
```python
config = {
    'width': 50,
    'height': 50,
    'boundary': 'wrap',  # or 'dead'
    'density': 0.3,  # Initial density
    'initial_state': None  # or numpy array
}
```

**Usage:**
```python
from simulations.conway import Conway2D

sim = Conway2D(config=config)
sim.run(steps=100)
state = sim.get_state()
```

### 3D Conway's Game of Life

Extension to 3D space with configurable rules.

**Configuration:**
```python
config = {
    'width': 20,
    'height': 20,
    'depth': 20,
    'boundary': 'wrap',
    'rule': (4, 5, 5, 5)  # (survive_min, survive_max, birth_min, birth_max)
}
```

## Cellular Automata

### Rule 110

1D cellular automaton known to be Turing complete.

**Configuration:**
```python
config = {
    'width': 100,
    'boundary': 'wrap',
    'density': 0.5
}
```

### Langton's Loops

Self-replicating 2D cellular automaton.

**Configuration:**
```python
config = {
    'width': 100,
    'height': 100
}
```

### Wireworld

Digital logic simulation using cellular automaton rules.

**Configuration:**
```python
config = {
    'width': 100,
    'height': 100,
    'num_electrons': 5
}
```

## Boids

Flocking behavior simulation with three forces:
- Alignment: Steer towards average heading of neighbors
- Cohesion: Steer towards average position of neighbors
- Separation: Steer to avoid crowding

**Configuration:**
```python
config = {
    'num_boids': 50,
    'width': 800,
    'height': 600,
    'alignment': 0.05,
    'cohesion': 0.05,
    'separation': 0.1,
    'separation_distance': 25,
    'max_speed': 4,
    'max_force': 0.1
}
```

## Genetic Algorithms

Evolutionary computation framework with configurable:
- Selection methods (tournament, roulette, rank)
- Crossover and mutation operators
- Genome types (binary, real, permutation)

**Configuration:**
```python
config = {
    'population_size': 50,
    'genome_length': 20,
    'mutation_rate': 0.01,
    'crossover_rate': 0.7,
    'selection_method': 'tournament',
    'tournament_size': 3,
    'elitism': 2,
    'genome_type': 'binary',
    'fitness_function': custom_fitness_function
}
```

## Tierra

Virtual machine for digital evolution where self-replicating programs evolve.

**Configuration:**
```python
config = {
    'memory_size': 10000,
    'num_creatures': 10,
    'mutation_rate': 0.001,
    'slice_quantum': 100
}
```

## BFF (BrainFuck Forever) Symbiosis

Computational symbiosis model using programs in multiple languages that form mutualistic partnerships based on output complementarity.

**Original Source**: Based on "Computational Life: How Well-formed, Self-replicating Programs Emerge from Simple Interaction" by Ben Laurie and others. The original BFF model has been implemented in Brainfuck, Forth, SUBLEQ, Z80, and Intel 8080. See `docs/bff_references.md` for more details.

**Supported Languages:**
- **brainfuck**: Esoteric language with 8 instructions
- **forth**: Stack-based language
- **subleq**: One-instruction set computer (subtract and branch)
- **z80**: Z80 CPU machine code emulation
- **8080**: Intel 8080 CPU machine code emulation

**Configuration:**
```python
config = {
    'num_programs': 20,  # Number of programs
    'language': 'brainfuck',  # Options: 'brainfuck', 'forth', 'subleq', 'z80', '8080'
    'memory_size': 30000,  # Interpreter memory size
    'max_code_length': 100,  # Maximum program length
    'mutation_rate': 0.01,  # Mutation rate per instruction
    'replication_threshold': 1000,  # Resources needed for replication
    'symbiosis_benefit': 0.1,  # Benefit from symbiotic relationships
    'initial_code': None  # Optional: list of initial programs
}
```

**Features:**
- Multiple language interpreters/emulators
- Programs form symbiotic relationships based on output complementarity
- Self-replication with mutation
- Fitness based on output diversity and code efficiency
- Language-specific instruction sets and mutation strategies

## Lenia

Continuous cellular automaton with smooth growth functions and kernels.

**Configuration:**
```python
config = {
    'width': 100,
    'height': 100,
    'mu': 0.15,  # Growth function center
    'sigma': 0.015,  # Growth function width
    'kernel_size': 13,
    'dt': 0.1  # Time step
}
```

## Stringmol / P-Systems

String rewriting system simulating molecular evolution with reactions and catalysis.

**Configuration:**
```python
config = {
    'alphabet': ['A', 'B', 'C', 'D'],
    'num_strings': 20,
    'max_length': 50,
    'mutation_rate': 0.01,
    'reaction_rate': 0.1,
    'catalysis_prob': 0.3
}
```

## Avida

Advanced digital evolution platform with expanded instruction set and fitness functions.

**Configuration:**
```python
config = {
    'memory_size': 10000,
    'num_creatures': 10,
    'mutation_rate': 0.001,
    'slice_quantum': 100,
    'energy_per_instruction': 1,
    'replication_threshold': 2000,
    'fitness_function': custom_fitness_function  # Optional
}
```

## Xenobots

Simulation of biological robots made from living cells with cilia-based locomotion.

**Configuration:**
```python
config = {
    'num_xenobots': 5,
    'cells_per_xenobot': 100,
    'world_size': 500,
    'cell_radius': 5,
    'adhesion_strength': 0.1,
    'contraction_strength': 0.05,
    'cilia_force': 0.02,
    'cilia_frequency': 1.0,
    'cell_type_ratio': 0.3  # Ratio of ciliated cells
}
```

