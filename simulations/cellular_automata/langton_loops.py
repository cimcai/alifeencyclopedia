"""Langton's Loops - self-replicating cellular automaton"""

import numpy as np
from scipy.signal import convolve2d
from ..base import BaseSimulation
from typing import Dict, Any, Optional, Tuple


class LangtonLoops(BaseSimulation):
    """Langton's Loops - 2D CA with self-replicating structures"""
    
    # State values: 0=empty, 1=sheath, 2=core, 3=transition
    EMPTY = 0
    SHEATH = 1
    CORE = 2
    TRANSITION = 3
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Langton's Loops
        
        Args:
            config: Configuration dictionary with keys:
                - width: Grid width (default: 100)
                - height: Grid height (default: 100)
                - initial_pattern: Initial loop pattern or None for default
        """
        super().__init__(config)
        self.width = self.config.get('width', 100)
        self.height = self.config.get('height', 100)
        self.grid = None
        
        self.initialize()
    
    def initialize(self):
        """Initialize the grid with a Langton's loop"""
        self.grid = np.zeros((self.height, self.width), dtype=np.uint8)
        
        if 'initial_pattern' in self.config:
            pattern = self.config['initial_pattern']
            y, x = self.height // 2, self.width // 2
            h, w = pattern.shape
            if y + h <= self.height and x + w <= self.width:
                self.grid[y:y+h, x:x+w] = pattern
        else:
            # Create a default Langton's loop pattern
            self._create_default_loop()
    
    def _create_default_loop(self):
        """Create a default Langton's loop pattern"""
        # Simplified Langton's loop - a basic self-replicating structure
        # This is a simplified version; full Langton's loops are more complex
        center_y, center_x = self.height // 2, self.width // 2
        
        # Create a simple loop structure
        loop_pattern = np.array([
            [0, 1, 1, 1, 0],
            [1, 2, 2, 2, 1],
            [1, 2, 0, 2, 1],
            [1, 2, 2, 2, 1],
            [0, 1, 1, 1, 0]
        ], dtype=np.uint8)
        
        h, w = loop_pattern.shape
        y_start = center_y - h // 2
        x_start = center_x - w // 2
        self.grid[y_start:y_start+h, x_start:x_start+w] = loop_pattern
    
    def step(self):
        """Perform one step of Langton's Loops"""
        # Simplified update rule for Langton's loops
        # In a full implementation, this would use a complex transition table
        new_grid = self.grid.copy()
        
        # Count neighbors of each type
        kernel = np.ones((3, 3), dtype=np.uint8)
        kernel[1, 1] = 0
        
        for state in [self.SHEATH, self.CORE, self.TRANSITION]:
            count = self._count_neighbors(state)
            
            # Simplified rules:
            # - Empty cells with 2-3 sheath neighbors become sheath
            # - Core cells replicate under certain conditions
            # - Transition cells evolve based on neighbors
            
            if state == self.EMPTY:
                mask = (self.grid == self.EMPTY) & (count >= 2) & (count <= 3)
                new_grid[mask] = self.SHEATH
            elif state == self.CORE:
                # Core cells persist
                pass
            elif state == self.TRANSITION:
                # Transition cells evolve
                mask = (self.grid == self.TRANSITION) & (count >= 1)
                new_grid[mask] = self.CORE
        
        self.grid = new_grid
    
    def apply_mutations(self):
        """Apply mutations: randomly change cell states with probability mutation_rate"""
        if not self.enable_mutations or self.mutation_rate <= 0:
            return
        
        # Randomly change cells based on mutation rate
        num_cells = self.width * self.height
        num_mutations = int(num_cells * self.mutation_rate)
        if num_mutations > 0:
            flat_indices = np.random.choice(num_cells, size=num_mutations, replace=False)
            y_indices = flat_indices // self.width
            x_indices = flat_indices % self.width
            # Randomly assign new state
            self.grid[y_indices, x_indices] = np.random.choice(
                [self.EMPTY, self.SHEATH, self.CORE, self.TRANSITION],
                size=num_mutations
            )
    
    def _count_neighbors(self, state_value: int) -> np.ndarray:
        """Count neighbors of a specific state"""
        kernel = np.ones((3, 3), dtype=np.uint8)
        kernel[1, 1] = 0
        
        state_mask = (self.grid == state_value).astype(np.uint8)
        count = convolve2d(state_mask, kernel, mode='same', boundary='wrap')
        return count
    
    def get_state(self) -> np.ndarray:
        """Get current grid state"""
        return self.grid.copy()
    
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of current state"""
        # Calculate entropy over 4 possible states
        unique, counts = np.unique(self.grid, return_counts=True)
        probs = counts / self.grid.size
        
        entropy = -np.sum(probs * np.log2(probs + 1e-10))
        return entropy

