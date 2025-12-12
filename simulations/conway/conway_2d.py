"""2D Conway's Game of Life implementation"""

import numpy as np
from scipy.signal import convolve2d
from ..base import BaseSimulation
from typing import Dict, Any, Optional, Tuple


class Conway2D(BaseSimulation):
    """2D Conway's Game of Life simulation"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize 2D Conway's Game of Life
        
        Args:
            config: Configuration dictionary with keys:
                - width: Grid width (default: 50)
                - height: Grid height (default: 50)
                - initial_state: Initial grid state (numpy array) or None for random
                - boundary: 'wrap' or 'dead' (default: 'wrap')
        """
        super().__init__(config)
        self.width = self.config.get('width', 50)
        self.height = self.config.get('height', 50)
        self.boundary = self.config.get('boundary', 'wrap')
        self.grid = None
        
        # Kernel for counting neighbors
        self.kernel = np.array([[1, 1, 1],
                                [1, 0, 1],
                                [1, 1, 1]], dtype=np.uint8)
        
        self.initialize()
    
    def initialize(self):
        """Initialize the grid"""
        if 'initial_state' in self.config:
            self.grid = self.config['initial_state'].copy().astype(np.uint8)
            if self.grid.shape != (self.height, self.width):
                raise ValueError(f"Initial state shape {self.grid.shape} doesn't match grid size ({self.height}, {self.width})")
        else:
            # Random initialization
            density = self.config.get('density', 0.3)
            self.grid = (np.random.random((self.height, self.width)) < density).astype(np.uint8)
    
    def step(self):
        """Perform one step of Conway's Game of Life"""
        # Count neighbors
        if self.boundary == 'wrap':
            neighbor_count = convolve2d(self.grid, self.kernel, mode='same', boundary='wrap')
        else:  # 'dead' boundary
            neighbor_count = convolve2d(self.grid, self.kernel, mode='same', boundary='fill', fillvalue=0)
        
        # Apply Conway's rules:
        # 1. Live cell with 2-3 neighbors survives
        # 2. Dead cell with exactly 3 neighbors becomes alive
        # 3. All other cells die or stay dead
        
        survival = (self.grid == 1) & ((neighbor_count == 2) | (neighbor_count == 3))
        birth = (self.grid == 0) & (neighbor_count == 3)
        
        self.grid = (survival | birth).astype(np.uint8)
    
    def apply_mutations(self):
        """Apply mutations: randomly flip cells with probability mutation_rate"""
        if not self.enable_mutations or self.mutation_rate <= 0:
            return
        
        # Randomly flip cells based on mutation rate
        num_cells = self.width * self.height
        num_mutations = int(num_cells * self.mutation_rate)
        
        if num_mutations > 0:
            # Randomly select cells to flip
            flat_indices = np.random.choice(num_cells, size=num_mutations, replace=False)
            y_indices = flat_indices // self.width
            x_indices = flat_indices % self.width
            self.grid[y_indices, x_indices] = 1 - self.grid[y_indices, x_indices]
    
    def get_state(self) -> np.ndarray:
        """Get current grid state"""
        return self.grid.copy()
    
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of current state"""
        # Flatten grid and calculate entropy of binary distribution
        p_alive = np.mean(self.grid)
        p_dead = 1.0 - p_alive
        
        if p_alive == 0 or p_alive == 1:
            return 0.0
        
        entropy = -p_alive * np.log2(p_alive) - p_dead * np.log2(p_dead)
        return entropy
    
    def add_pattern(self, pattern: np.ndarray, x: int, y: int):
        """Add a pattern to the grid at position (x, y)"""
        h, w = pattern.shape
        if x + w <= self.width and y + h <= self.height:
            self.grid[y:y+h, x:x+w] = pattern
    
    def clear(self):
        """Clear the grid"""
        self.grid = np.zeros((self.height, self.width), dtype=np.uint8)

