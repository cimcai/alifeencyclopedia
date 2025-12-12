"""Rule 30 cellular automaton implementation

Rule 30 is an elementary cellular automaton rule discovered by Stephen Wolfram.
It exhibits complex, seemingly random behavior and is known for its use in
pseudorandom number generation.

Reference: Wolfram, S. (2002). A New Kind of Science. Wolfram Media.
"""

import numpy as np
from ..base import BaseSimulation
from typing import Dict, Any, Optional


class Rule30(BaseSimulation):
    """Rule 30 1D cellular automaton - exhibits complex behavior"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Rule 30 CA
        
        Args:
            config: Configuration dictionary with keys:
                - width: Number of cells (default: 100)
                - initial_state: Initial state array or None for random
                - boundary: 'wrap' or 'dead' (default: 'wrap')
        """
        super().__init__(config)
        self.width = self.config.get('width', 100)
        self.boundary = self.config.get('boundary', 'wrap')
        self.grid = None
        
        # Rule 30 lookup table: 111->0, 110->0, 101->0, 100->1, 011->1, 010->1, 001->1, 000->0
        # Binary: 00011110 = 30 in decimal
        self.rule_table = np.array([0, 1, 1, 1, 1, 0, 0, 0], dtype=np.uint8)
        
        self.initialize()
    
    def initialize(self):
        """Initialize the grid"""
        if 'initial_state' in self.config:
            self.grid = self.config['initial_state'].copy().astype(np.uint8)
            if len(self.grid) != self.width:
                raise ValueError(f"Initial state length {len(self.grid)} doesn't match width {self.width}")
        else:
            # Random initialization
            density = self.config.get('density', 0.5)
            self.grid = (np.random.random(self.width) < density).astype(np.uint8)
    
    def step(self):
        """Perform one step of Rule 30"""
        # Create neighborhoods: each cell and its two neighbors
        if self.boundary == 'wrap':
            neighborhoods = np.column_stack([
                np.roll(self.grid, 1),
                self.grid,
                np.roll(self.grid, -1)
            ])
        else:  # 'dead' boundary
            neighborhoods = np.column_stack([
                np.pad(self.grid[:-1], (1, 0), mode='constant'),
                self.grid,
                np.pad(self.grid[1:], (0, 1), mode='constant')
            ])
        
        # Convert neighborhoods to rule indices (0-7)
        # Pattern: left, center, right -> index = left*4 + center*2 + right
        rule_indices = (neighborhoods[:, 0] << 2) | (neighborhoods[:, 1] << 1) | neighborhoods[:, 2]
        
        # Apply rule
        self.grid = self.rule_table[rule_indices]
    
    def apply_mutations(self):
        """Apply mutations: randomly flip cells with probability mutation_rate"""
        if not self.enable_mutations or self.mutation_rate <= 0:
            return
        
        # Randomly flip cells based on mutation rate
        num_mutations = int(self.width * self.mutation_rate)
        if num_mutations > 0:
            indices = np.random.choice(self.width, size=num_mutations, replace=False)
            self.grid[indices] = 1 - self.grid[indices]
    
    def get_state(self) -> np.ndarray:
        """Get current grid state"""
        return self.grid.copy()
    
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of current state"""
        p_alive = np.mean(self.grid)
        p_dead = 1.0 - p_alive
        
        if p_alive == 0 or p_alive == 1:
            return 0.0
        
        entropy = -p_alive * np.log2(p_alive) - p_dead * np.log2(p_dead)
        return entropy
