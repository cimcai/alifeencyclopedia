"""Langton's Loops - self-replicating cellular automaton.

Implements Langton's Loops as an 8-state, von Neumann (4-neighbour) cellular
automaton with the complete 219-rule transition table (876 rules with 4-fold
rotational symmetry) and the canonical seed loop. Seeded with a single loop, the
automaton extends a construction arm, copies its genome into it, and pinches off a
daughter loop, which reproduces in turn --- tiling the plane with a growing colony.

Reference: Langton, C. G. (1984). Self-reproduction in cellular automata.
Physica D: Nonlinear Phenomena, 10(1-2), 135-144.
"""

import numpy as np
from ..base import BaseSimulation
from typing import Dict, Any, Optional
from .langton_loops_rules import LOOKUP, seed_loop


class LangtonLoops(BaseSimulation):
    """Langton's Loops - 2D CA with self-replicating structures.

    8-state system, von Neumann neighbourhood (north, east, south, west), updated
    by the full 219-rule table compiled into a dense lookup array. The grid uses a
    dead (zero) boundary, matching the standard unbounded-plane presentation.
    """

    EMPTY = 0        # background
    SHEATH = 2       # loop sheath
    CORE = 1         # a core/genome signal state
    TRANSITION = 7   # active construction signal

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Langton's Loops.

        Args:
            config: Configuration dictionary with keys:
                - width: Grid width (default: 100)
                - height: Grid height (default: 100)
                - initial_pattern: Optional explicit seed array (uint8, 8-state).
        """
        super().__init__(config)
        self.width = self.config.get('width', 100)
        self.height = self.config.get('height', 100)
        self.grid = None
        self.has_transition_table = True
        self.initialize()

    def initialize(self):
        """Initialize the grid with the canonical Langton loop."""
        self.grid = np.zeros((self.height, self.width), dtype=np.uint8)

        if 'initial_pattern' in self.config:
            pattern = np.asarray(self.config['initial_pattern'], dtype=np.uint8)
        else:
            pattern = seed_loop()

        h, w = pattern.shape
        if h > self.height or w > self.width:
            raise ValueError(
                f"Seed pattern {pattern.shape} does not fit grid "
                f"{(self.height, self.width)}")
        y = (self.height - h) // 2
        x = (self.width - w) // 2
        self.grid[y:y + h, x:x + w] = pattern

    def step(self):
        """Advance one synchronous step using the full transition table."""
        g = self.grid
        north = np.zeros_like(g)
        north[1:, :] = g[:-1, :]
        south = np.zeros_like(g)
        south[:-1, :] = g[1:, :]
        west = np.zeros_like(g)
        west[:, 1:] = g[:, :-1]
        east = np.zeros_like(g)
        east[:, :-1] = g[:, 1:]
        self.grid = LOOKUP[g, north, east, south, west]

    def apply_mutations(self):
        """Apply mutations: randomly reassign cell states with prob mutation_rate."""
        if not self.enable_mutations or self.mutation_rate <= 0:
            return
        num_cells = self.width * self.height
        num_mutations = int(num_cells * self.mutation_rate)
        if num_mutations > 0:
            flat = np.random.choice(num_cells, size=num_mutations, replace=False)
            ys = flat // self.width
            xs = flat % self.width
            self.grid[ys, xs] = np.random.randint(0, 8, size=num_mutations, dtype=np.uint8)

    def get_state(self) -> np.ndarray:
        """Get current grid state."""
        return self.grid.copy()

    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of current state over the 8 states."""
        _, counts = np.unique(self.grid, return_counts=True)
        probs = counts / self.grid.size
        return float(-np.sum(probs * np.log2(probs + 1e-12)))

    def count_loops(self) -> int:
        """Rough count of distinct loop bodies via connected components of sheath.

        Used to verify replication (a growing count indicates daughter loops).
        """
        from scipy.ndimage import label
        mask = (self.grid == self.SHEATH)
        _, n = label(mask)
        return int(n)
