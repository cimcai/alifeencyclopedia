"""Xenobots - Simplified simulation inspired by Xenopus cell-based robots

NOTE: This is a SIMPLIFIED CONCEPTUAL SIMULATION, not a biologically accurate model.
See docs/xenobots_references.md for details on what's from the source material vs simplified.

Original research:
Kriegman, S., Blackiston, D., Levin, M., & Bongard, J. (2020). 
A scalable pipeline for designing reconfigurable organisms. 
Proceedings of the National Academy of Sciences, 117(4), 1853-1859.
"""

import numpy as np
from scipy.spatial.distance import cdist
from ..base import BaseSimulation
from typing import Dict, Any, Optional, List, Tuple


class Xenobots(BaseSimulation):
    """Xenobots - Simplified simulation inspired by biological robots made from living cells
    
    WARNING: This implementation uses simplified physics and does NOT accurately model
    the biological mechanisms described in the original Xenobots research paper.
    See docs/xenobots_references.md for implementation details and limitations.
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Xenobots simulation
        
        Args:
            config: Configuration dictionary with keys:
                - num_xenobots: Number of xenobots (default: 5)
                - cells_per_xenobot: Number of cells per xenobot (default: 100)
                - world_size: Size of 2D world (default: 500)
                - cell_radius: Radius of each cell (default: 5)
                - adhesion_strength: Cell-cell adhesion strength (default: 0.1)
                - contraction_strength: Cell contraction strength (default: 0.05)
                - cilia_force: Force from cilia beating (default: 0.02)
                - cilia_frequency: Frequency of cilia beating (default: 1.0)
                - cell_type_ratio: Ratio of ciliated to non-ciliated cells (default: 0.3)
        """
        super().__init__(config)
        self.num_xenobots = self.config.get('num_xenobots', 5)
        self.cells_per_xenobot = self.config.get('cells_per_xenobot', 100)
        self.world_size = self.config.get('world_size', 500)
        self.cell_radius = self.config.get('cell_radius', 5)
        self.adhesion_strength = self.config.get('adhesion_strength', 0.1)
        self.contraction_strength = self.config.get('contraction_strength', 0.05)
        self.cilia_force = self.config.get('cilia_force', 0.02)
        self.cilia_frequency = self.config.get('cilia_frequency', 1.0)
        self.cell_type_ratio = self.config.get('cell_type_ratio', 0.3)
        
        # Xenobots: list of dictionaries, each containing cells
        self.xenobots = []
        self.time = 0.0
        
        self.initialize()
    
    def initialize(self):
        """Initialize xenobots with cells"""
        self.xenobots = []
        
        for bot_id in range(self.num_xenobots):
            # Create cells for this xenobot
            cells = []
            center_x = np.random.uniform(self.world_size * 0.2, self.world_size * 0.8)
            center_y = np.random.uniform(self.world_size * 0.2, self.world_size * 0.8)
            
            for cell_id in range(self.cells_per_xenobot):
                # Random position around center
                angle = np.random.uniform(0, 2 * np.pi)
                radius = np.random.uniform(0, self.cells_per_xenobot * 0.1)
                
                x = center_x + radius * np.cos(angle)
                y = center_y + radius * np.sin(angle)
                
                # Cell type: ciliated or non-ciliated
                is_ciliated = np.random.random() < self.cell_type_ratio
                
                cell = {
                    'id': cell_id,
                    'position': np.array([x, y], dtype=float),
                    'velocity': np.array([0.0, 0.0], dtype=float),
                    'is_ciliated': is_ciliated,
                    'cilia_phase': np.random.uniform(0, 2 * np.pi) if is_ciliated else 0
                }
                cells.append(cell)
            
            xenobot = {
                'id': bot_id,
                'cells': cells,
                'center': np.array([center_x, center_y], dtype=float)
            }
            self.xenobots.append(xenobot)
    
    def _calculate_cell_forces(self, cell: Dict, xenobot: Dict) -> np.ndarray:
        """Calculate forces on a cell"""
        force = np.zeros(2)
        
        # Adhesion forces (attraction to nearby cells in same xenobot)
        for other_cell in xenobot['cells']:
            if other_cell['id'] == cell['id']:
                continue
            
            distance = np.linalg.norm(cell['position'] - other_cell['position'])
            if distance < self.cell_radius * 3:  # Interaction range
                direction = (other_cell['position'] - cell['position']) / (distance + 1e-6)
                # Attraction when too far, repulsion when too close
                if distance > self.cell_radius * 2:
                    force += self.adhesion_strength * direction
                else:
                    force -= self.contraction_strength * direction
        
        # Cilia force (propulsion)
        if cell['is_ciliated']:
            # Cilia beat in a direction based on phase
            cilia_direction = np.array([
                np.cos(cell['cilia_phase']),
                np.sin(cell['cilia_phase'])
            ])
            force += self.cilia_force * cilia_direction
        
        # Boundary forces (keep cells in world)
        if cell['position'][0] < 0:
            force[0] += 0.1
        elif cell['position'][0] > self.world_size:
            force[0] -= 0.1
        
        if cell['position'][1] < 0:
            force[1] += 0.1
        elif cell['position'][1] > self.world_size:
            force[1] -= 0.1
        
        return force
    
    def _update_xenobot_center(self, xenobot: Dict):
        """Update xenobot center of mass"""
        positions = np.array([cell['position'] for cell in xenobot['cells']])
        xenobot['center'] = np.mean(positions, axis=0)
    
    def step(self):
        """Perform one step of Xenobots simulation"""
        dt = 0.1
        self.time += dt
        
        for xenobot in self.xenobots:
            # Update cilia phases
            for cell in xenobot['cells']:
                if cell['is_ciliated']:
                    cell['cilia_phase'] += self.cilia_frequency * dt * 2 * np.pi
                    cell['cilia_phase'] = cell['cilia_phase'] % (2 * np.pi)
            
            # Calculate and apply forces
            for cell in xenobot['cells']:
                force = self._calculate_cell_forces(cell, xenobot)
                
                # Update velocity (with damping)
                cell['velocity'] = cell['velocity'] * 0.9 + force * dt
                
                # Limit velocity
                max_velocity = 5.0
                velocity_mag = np.linalg.norm(cell['velocity'])
                if velocity_mag > max_velocity:
                    cell['velocity'] = cell['velocity'] / velocity_mag * max_velocity
                
                # Update position
                cell['position'] += cell['velocity'] * dt
            
            # Update xenobot center
            self._update_xenobot_center(xenobot)
        
        # Xenobot-xenobot interactions (collision/repulsion)
        for i, bot1 in enumerate(self.xenobots):
            for bot2 in self.xenobots[i+1:]:
                distance = np.linalg.norm(bot1['center'] - bot2['center'])
                if distance < self.cells_per_xenobot * 0.2:  # Interaction range
                    # Repulsion between xenobots
                    direction = (bot1['center'] - bot2['center']) / (distance + 1e-6)
                    repulsion_force = 0.05 * direction
                    
                    # Apply to all cells
                    for cell in bot1['cells']:
                        cell['velocity'] += repulsion_force * dt
                    for cell in bot2['cells']:
                        cell['velocity'] -= repulsion_force * dt
    
    def get_state(self) -> Dict[str, Any]:
        """Get current simulation state"""
        return {
            'xenobots': [
                {
                    'id': bot['id'],
                    'center': bot['center'].copy(),
                    'num_cells': len(bot['cells']),
                    'ciliated_ratio': sum(1 for c in bot['cells'] if c['is_ciliated']) / len(bot['cells'])
                }
                for bot in self.xenobots
            ],
            'num_xenobots': len(self.xenobots),
            'time': self.time
        }
    
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of xenobot configuration"""
        # Calculate entropy based on cell distribution
        all_positions = []
        for xenobot in self.xenobots:
            for cell in xenobot['cells']:
                all_positions.append(cell['position'])
        
        if not all_positions:
            return 0.0
        
        positions = np.array(all_positions)
        
        # Discretize positions
        bins = 20
        x_bins = np.linspace(0, self.world_size, bins)
        y_bins = np.linspace(0, self.world_size, bins)
        
        hist, _, _ = np.histogram2d(positions[:, 0], positions[:, 1], bins=[x_bins, y_bins])
        hist_flat = hist.flatten()
        hist_flat = hist_flat[hist_flat > 0]
        
        if len(hist_flat) == 0:
            return 0.0
        
        probs = hist_flat / hist_flat.sum()
        entropy = -np.sum(probs * np.log2(probs + 1e-10))
        
        return entropy

