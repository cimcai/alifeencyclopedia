"""Langton's Loops - self-replicating cellular automaton

Implements Langton's Loops 8-state cellular automaton with transition table.
Original specification: Langton, C. G. (1984). Self-reproduction in cellular automata.
Uses 219 transition rules with rotational symmetry (876 total rules).

Reference: Langton, C. G. (1984). Self-reproduction in cellular automata.
Physica D: Nonlinear Phenomena, 10(1-2), 135-144.
"""

import numpy as np
from scipy.signal import convolve2d
from ..base import BaseSimulation
from typing import Dict, Any, Optional, Tuple
from .langton_loops_rules import lookup_transition, TRANSITION_TABLE


class LangtonLoops(BaseSimulation):
    """Langton's Loops - 2D CA with self-replicating structures
    
    Uses 8-state system with von Neumann neighborhood (4 neighbors: left, right, top, bottom).
    Transition table contains 219 rules, each with 4 rotations (876 total rules).
    """
    
    # 8-state system (expanded from 4-state simplified version)
    EMPTY = 0
    STATE_1 = 1  # Sheath component 1
    STATE_2 = 2  # Sheath component 2
    STATE_3 = 3  # Sheath component 3
    STATE_4 = 4  # Core component 1
    STATE_5 = 5  # Core component 2
    STATE_6 = 6  # Core component 3
    STATE_7 = 7  # Transition/Active component
    
    # Legacy aliases for backward compatibility
    SHEATH = 1
    CORE = 4
    TRANSITION = 7
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Langton's Loops
        
        Args:
            config: Configuration dictionary with keys:
                - width: Grid width (default: 100)
                - height: Grid height (default: 100)
                - initial_pattern: Initial loop pattern or None for default
                - use_full_rules: Use full 219-rule transition table (default: True)
                - use_simplified: Use simplified 4-state rules (default: False)
        """
        super().__init__(config)
        self.width = self.config.get('width', 100)
        self.height = self.config.get('height', 100)
        self.use_full_rules = self.config.get('use_full_rules', True)
        self.use_simplified = self.config.get('use_simplified', False)
        self.grid = None
        
        # Check if we have transition rules loaded
        self.has_transition_table = len(TRANSITION_TABLE) > 0
        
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
        if self.use_simplified or not self.has_transition_table:
            self._step_simplified()
        else:
            self._step_full_rules()
    
    def _step_full_rules(self):
        """Step using full 219-rule transition table"""
        new_grid = self.grid.copy()
        
        # Von Neumann neighborhood: left, right, top, bottom
        for y in range(self.height):
            for x in range(self.width):
                current_state = self.grid[y, x]
                
                # Get von Neumann neighbors (left, right, top, bottom)
                left = self.grid[y, (x - 1) % self.width]
                right = self.grid[y, (x + 1) % self.width]
                top = self.grid[(y - 1) % self.height, x]
                bottom = self.grid[(y + 1) % self.height, x]
                
                # Look up transition
                new_state = lookup_transition(current_state, left, right, top, bottom)
                new_grid[y, x] = new_state
        
        self.grid = new_grid
    
    def _step_simplified(self):
        """Step using simplified 4-state rules (backward compatibility)"""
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
            # Randomly assign new state (8-state system)
            if self.use_full_rules:
                self.grid[y_indices, x_indices] = np.random.choice(
                    [self.EMPTY, self.STATE_1, self.STATE_2, self.STATE_3,
                     self.STATE_4, self.STATE_5, self.STATE_6, self.STATE_7],
                    size=num_mutations
                )
            else:
                # Simplified 4-state system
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
        # Calculate entropy over 8 possible states (or 4 if simplified)
        unique, counts = np.unique(self.grid, return_counts=True)
        probs = counts / self.grid.size
        
        entropy = -np.sum(probs * np.log2(probs + 1e-10))
        return entropy
    
    def load_transition_rules_from_file(self, filepath: str):
        """Load transition rules from a file
        
        Expected format: one rule per line
        Format: C W X Y Z N
        Where C=current state, W/X/Y/Z=neighbors, N=new state
        
        Args:
            filepath: Path to rules file
        """
        global TRANSITION_TABLE
        from .langton_loops_rules import generate_rotated_rules
        
        rules = []
        try:
            with open(filepath, 'r') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue
                    parts = line.split()
                    if len(parts) == 6:
                        c = int(parts[0])
                        w, x, y, z = int(parts[1]), int(parts[2]), int(parts[3]), int(parts[4])
                        n = int(parts[5])
                        rules.append((c, (w, x, y, z), n))
            
            TRANSITION_TABLE = generate_rotated_rules(rules)
            self.has_transition_table = len(TRANSITION_TABLE) > 0
            print(f"Loaded {len(rules)} rules ({len(TRANSITION_TABLE)} with rotations)")
        except FileNotFoundError:
            print(f"Rules file not found: {filepath}")
        except Exception as e:
            print(f"Error loading rules: {e}")

