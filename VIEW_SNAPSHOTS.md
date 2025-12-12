# Viewing Simulation Snapshots

## Quick Access

All snapshot images are in: **`data/processed/snapshots/`**

## Viewing Options

### 1. HTML Gallery (Recommended)
Open the gallery in your browser:
```bash
open data/processed/snapshots/gallery.html
```

Or navigate to: `data/processed/snapshots/gallery.html`

### 2. Individual Images
View specific simulation snapshots:
```bash
# List all snapshots
ls data/processed/snapshots/*.png

# Open a specific one
open data/processed/snapshots/conway_2d_step50.png
```

### 3. Python/Matplotlib
```python
from matplotlib import image
import matplotlib.pyplot as plt

img = image.imread('data/processed/snapshots/conway_2d_step50.png')
plt.imshow(img)
plt.axis('off')
plt.show()
```

## Available Snapshots

Each simulation has a snapshot showing its state after 50 steps:

- **conway_2d_step50.png** - 2D Conway's Game of Life grid
- **conway_3d_step50.png** - 3D Conway's Game of Life (middle slice)
- **rule110_step50.png** - Rule 110 1D cellular automaton
- **langton_loops_step50.png** - Langton's Loops (color-coded states)
- **wireworld_step50.png** - Wireworld digital logic simulation
- **genetic_algorithm_step50.png** - Genetic algorithm fitness distribution
- **tierra_step50.png** - Tierra memory visualization
- **lenia_step50.png** - Lenia continuous cellular automaton
- **stringmol_step50.png** - Stringmol string length distribution
- **avida_step50.png** - Avida memory visualization
- **xenobots_step50.png** - Xenobots positions (circles)
- **bff_brainfuck_step50.png** - BFF Brainfuck code length vs fitness
- **bff_forth_step50.png** - BFF Forth code length vs fitness

## Regenerating Snapshots

To generate snapshots with different step counts:

```bash
python generate_snapshots.py [steps]
```

Examples:
```bash
python generate_snapshots.py 25   # After 25 steps
python generate_snapshots.py 100  # After 100 steps
python generate_snapshots.py 200  # After 200 steps
```

## What Each Snapshot Shows

- **Grid-based simulations** (Conway, Wireworld, etc.): Show the current state of the grid
- **Particle simulations** (Boids, Xenobots): Show positions and movements
- **Evolutionary algorithms** (GA, Tierra, Avida): Show population distributions or memory states
- **BFF languages**: Show code length vs fitness scatter plots

These snapshots are similar to figures shown in research papers, showing the visual state of each simulation system.

