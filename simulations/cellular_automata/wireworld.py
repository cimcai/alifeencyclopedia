"""Wireworld - digital logic simulation cellular automaton"""

import numpy as np
from scipy.signal import convolve2d
from ..base import BaseSimulation
from typing import Dict, Any, Optional


class Wireworld(BaseSimulation):
    """Wireworld - 2D CA that simulates digital logic circuits"""
    
    # State values: 0=empty, 1=conductor, 2=electron_head, 3=electron_tail
    EMPTY = 0
    CONDUCTOR = 1
    ELECTRON_HEAD = 2
    ELECTRON_TAIL = 3
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Wireworld
        
        Args:
            config: Configuration dictionary with keys:
                - width: Grid width (default: 100)
                - height: Grid height (default: 100)
                - initial_state: Initial grid state or None for random
        """
        super().__init__(config)
        self.width = self.config.get('width', 100)
        self.height = self.config.get('height', 100)
        self.grid = None
        
        # Kernel for counting electron heads (neighbors)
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
            # Random initialization with mostly conductors
            self.grid = np.random.choice([self.EMPTY, self.CONDUCTOR], 
                                        size=(self.height, self.width),
                                        p=[0.3, 0.7]).astype(np.uint8)
            
            # Add some electron heads
            num_heads = self.config.get('num_electrons', 5)
            positions = np.random.choice(self.height * self.width, num_heads, replace=False)
            for pos in positions:
                y, x = divmod(pos, self.width)
                if self.grid[y, x] == self.CONDUCTOR:
                    self.grid[y, x] = self.ELECTRON_HEAD
    
    def step(self):
        """Perform one step of Wireworld"""
        new_grid = self.grid.copy()
        
        # Rule 1: Electron heads become electron tails
        new_grid[self.grid == self.ELECTRON_HEAD] = self.ELECTRON_TAIL
        
        # Rule 2: Electron tails become conductors
        new_grid[self.grid == self.ELECTRON_TAIL] = self.CONDUCTOR
        
        # Rule 3: Conductors with 1 or 2 electron head neighbors become electron heads
        head_mask = (self.grid == self.ELECTRON_HEAD).astype(np.uint8)
        head_neighbors = convolve2d(head_mask, self.kernel, mode='same', boundary='wrap')
        
        conductor_mask = (self.grid == self.CONDUCTOR)
        activation_mask = conductor_mask & ((head_neighbors == 1) | (head_neighbors == 2))
        new_grid[activation_mask] = self.ELECTRON_HEAD
        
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
            # Randomly assign new state (0=empty, 1=conductor, 2=electron_head, 3=electron_tail)
            self.grid[y_indices, x_indices] = np.random.choice([0, 1, 2, 3], size=num_mutations)
    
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
    
    def add_wire(self, x1: int, y1: int, x2: int, y2: int):
        """Add a conductor wire between two points"""
        # Simple line drawing algorithm
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy
        
        x, y = x1, y1
        while True:
            if 0 <= x < self.width and 0 <= y < self.height:
                if self.grid[y, x] == self.EMPTY:
                    self.grid[y, x] = self.CONDUCTOR
            
            if x == x2 and y == y2:
                break
            
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

