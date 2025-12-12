"""3D Conway's Game of Life implementation"""

import numpy as np
from scipy.ndimage import convolve
from ..base import BaseSimulation
from typing import Dict, Any, Optional


class Conway3D(BaseSimulation):
    """3D Conway's Game of Life simulation"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize 3D Conway's Game of Life
        
        Args:
            config: Configuration dictionary with keys:
                - width: Grid width (default: 20)
                - height: Grid height (default: 20)
                - depth: Grid depth (default: 20)
                - initial_state: Initial grid state (numpy array) or None for random
                - boundary: 'wrap' or 'dead' (default: 'wrap')
                - rule: Tuple of (survive_min, survive_max, birth_min, birth_max)
                        Default: (4, 5, 5, 5) for 3D Conway
        """
        super().__init__(config)
        self.width = self.config.get('width', 20)
        self.height = self.config.get('height', 20)
        self.depth = self.config.get('depth', 20)
        self.boundary = self.config.get('boundary', 'wrap')
        
        # 3D Conway rules: cell survives with 4-5 neighbors, born with 5 neighbors
        rule = self.config.get('rule', (4, 5, 5, 5))
        self.survive_min, self.survive_max, self.birth_min, self.birth_max = rule
        
        self.grid = None
        
        # 3D kernel for counting neighbors (26 neighbors in 3D)
        self.kernel = np.ones((3, 3, 3), dtype=np.uint8)
        self.kernel[1, 1, 1] = 0  # Don't count center cell
        
        self.initialize()
    
    def initialize(self):
        """Initialize the grid"""
        if 'initial_state' in self.config:
            self.grid = self.config['initial_state'].copy().astype(np.uint8)
            if self.grid.shape != (self.depth, self.height, self.width):
                raise ValueError(f"Initial state shape {self.grid.shape} doesn't match grid size ({self.depth}, {self.height}, {self.width})")
        else:
            # Random initialization
            density = self.config.get('density', 0.2)
            self.grid = (np.random.random((self.depth, self.height, self.width)) < density).astype(np.uint8)
    
    def step(self):
        """Perform one step of 3D Conway's Game of Life"""
        # Count neighbors
        if self.boundary == 'wrap':
            neighbor_count = convolve(self.grid, self.kernel, mode='wrap')
        else:  # 'dead' boundary
            neighbor_count = convolve(self.grid, self.kernel, mode='constant', cval=0)
        
        # Apply 3D Conway's rules
        survival = (self.grid == 1) & (neighbor_count >= self.survive_min) & (neighbor_count <= self.survive_max)
        birth = (self.grid == 0) & (neighbor_count >= self.birth_min) & (neighbor_count <= self.birth_max)
        
        self.grid = (survival | birth).astype(np.uint8)
    
    def apply_mutations(self):
        """Apply mutations: randomly flip cells with probability mutation_rate"""
        if not self.enable_mutations or self.mutation_rate <= 0:
            return
        
        # Randomly flip cells based on mutation rate
        num_cells = self.width * self.height * self.depth
        num_mutations = int(num_cells * self.mutation_rate)
        
        if num_mutations > 0:
            # Randomly select cells to flip
            flat_indices = np.random.choice(num_cells, size=num_mutations, replace=False)
            z_indices = flat_indices // (self.width * self.height)
            remainder = flat_indices % (self.width * self.height)
            y_indices = remainder // self.width
            x_indices = remainder % self.width
            self.grid[z_indices, y_indices, x_indices] = 1 - self.grid[z_indices, y_indices, x_indices]
    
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
    
    def add_pattern(self, pattern: np.ndarray, x: int, y: int, z: int):
        """Add a pattern to the grid at position (x, y, z)"""
        d, h, w = pattern.shape
        if x + w <= self.width and y + h <= self.height and z + d <= self.depth:
            self.grid[z:z+d, y:y+h, x:x+w] = pattern
    
    def clear(self):
        """Clear the grid"""
        self.grid = np.zeros((self.depth, self.height, self.width), dtype=np.uint8)

