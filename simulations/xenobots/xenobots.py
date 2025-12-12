"""Xenobots - 3D Voxel-based implementation aligned with reconfigurable_organisms

Based on the actual implementation from:
https://github.com/skriegman/reconfigurable_organisms

This implementation uses:
- 3D voxel grid representation (like the actual system)
- Simplified CPPN-like generation
- Temperature-based muscle actuation
- Proper validation (voxel density, muscle requirement)

Original research:
Kriegman, S., Blackiston, D., Levin, M., & Bongard, J. (2020). 
A scalable pipeline for designing reconfigurable organisms. 
Proceedings of the National Academy of Sciences, 117(4), 1853-1859.
"""

import numpy as np
from scipy.spatial.distance import cdist
from ..base import BaseSimulation
from typing import Dict, Any, Optional, List, Tuple
import random
import copy
from mpl_toolkits.mplot3d import Axes3D


class SimpleCPPN:
    """Simplified CPPN (Compositional Pattern Producing Network) for generating voxel structures
    
    In the actual system, CPPNs generate phase offsets and material types.
    This is a simplified version that generates similar patterns.
    """
    
    def __init__(self, seed: Optional[int] = None):
        self.rng = np.random.RandomState(seed)
        # Simple network: distance-based activation
        self.weights = self.rng.randn(4, 4) * 0.5
    
    def query(self, x: float, y: float, z: float, cx: float, cy: float, cz: float) -> Tuple[float, float]:
        """Query CPPN for phase offset and material type at position (x,y,z) relative to center (cx,cy,cz)
        
        Returns:
            (phase_offset, material_type)
            phase_offset: Phase offset for muscle contraction (0-2π)
            material_type: 0=empty, 1=passive, 2=muscle
        """
        # Normalized distance from center
        dx = (x - cx) / max(abs(x - cx) + 1e-6, 1)
        dy = (y - cy) / max(abs(y - cy) + 1e-6, 1)
        dz = (z - cz) / max(abs(z - cz) + 1e-6, 1)
        dist = np.sqrt(dx**2 + dy**2 + dz**2)
        
        # Simple activation function
        inputs = np.array([dx, dy, dz, dist])
        # First layer: 4 inputs -> 4 hidden units
        hidden = np.tanh(np.dot(self.weights, inputs))
        # Second layer: 4 hidden -> 2 outputs
        output = np.tanh(np.dot(self.weights[:2], hidden))
        
        # Phase offset: 0 to 2π
        phase_offset = (output[0] + 1) * np.pi
        
        # Material: threshold to decide empty/passive/muscle
        material_val = output[1]
        if material_val < -0.3:
            material_type = 0  # Empty
        elif material_val < 0.3:
            material_type = 1  # Passive material
        else:
            material_type = 2  # Muscle
        
        return phase_offset, material_type
    
    def mutate(self, mutation_rate: float = 0.1):
        """Mutate CPPN weights"""
        mask = self.rng.random(self.weights.shape) < mutation_rate
        self.weights[mask] += self.rng.randn(np.sum(mask)) * 0.1


class Xenobots(BaseSimulation):
    """Xenobots - 3D Voxel-based implementation
    
    More accurate to the actual reconfigurable_organisms system:
    - 3D voxel grid representation
    - CPPN-based generation
    - Temperature-based muscle actuation
    - Proper validation
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Xenobots simulation
        
        Args:
            config: Configuration dictionary with keys:
                - num_xenobots: Number of xenobots (default: 3)
                - voxel_size: 3D size of each xenobot, e.g., (8, 8, 7) (default: (8, 8, 7))
                - world_size: Size of 3D world (default: 100)
                - voxel_dimension: Physical size of each voxel in meters (default: 0.01)
                - min_percent_full: Minimum voxel density (default: 0.25)
                - temp_amp: Temperature amplitude for muscle contraction (default: 39.47)
                - temp_freq: Temperature oscillation frequency (default: 5.0)
                - temp_base: Base temperature (default: 25.0)
                - muscle_stiffness: Stiffness of muscle material (default: 1e7)
                - passive_stiffness: Stiffness of passive material (default: 1e7)
                - mutation_rate: Mutation rate for CPPNs (default: 0.1)
        """
        super().__init__(config)
        
        # Voxel configuration
        self.num_xenobots = self.config.get('num_xenobots', 3)
        voxel_size = self.config.get('voxel_size', (8, 8, 7))
        self.voxel_size_x = voxel_size[0]
        self.voxel_size_y = voxel_size[1]
        self.voxel_size_z = voxel_size[2]
        self.world_size = self.config.get('world_size', 100)
        self.voxel_dimension = self.config.get('voxel_dimension', 0.01)  # meters
        self.min_percent_full = self.config.get('min_percent_full', 0.25)
        
        # Temperature-based actuation
        self.temp_amp = self.config.get('temp_amp', 39.47)  # Temperature amplitude
        self.temp_freq = self.config.get('temp_freq', 5.0)  # Frequency in Hz
        self.temp_base = self.config.get('temp_base', 25.0)  # Base temperature
        self.muscle_stiffness = self.config.get('muscle_stiffness', 1e7)
        self.passive_stiffness = self.config.get('passive_stiffness', 1e7)
        
        # Mutation
        self.mutation_rate = self.config.get('mutation_rate', 0.1)
        
        # Xenobots: list of dictionaries, each containing voxel grid and CPPN
        self.xenobots = []
        self.time = 0.0
        
        self.initialize()
    
    def initialize(self):
        """Initialize xenobots with CPPN-generated voxel structures"""
        self.xenobots = []
        
        for bot_id in range(self.num_xenobots):
            # Create CPPN for this xenobot
            cppn = SimpleCPPN(seed=random.randint(0, 1000000))
            
            # Generate voxel grid
            material_grid = np.zeros((self.voxel_size_x, self.voxel_size_y, self.voxel_size_z), dtype=np.int32)
            phase_grid = np.zeros((self.voxel_size_x, self.voxel_size_y, self.voxel_size_z), dtype=np.float32)
            
            # Center of voxel grid
            cx = self.voxel_size_x / 2.0
            cy = self.voxel_size_y / 2.0
            cz = self.voxel_size_z / 2.0
            
            # Generate structure using CPPN
            for x in range(self.voxel_size_x):
                for y in range(self.voxel_size_y):
                    for z in range(self.voxel_size_z):
                        phase, material = cppn.query(x, y, z, cx, cy, cz)
                        material_grid[x, y, z] = material
                        phase_grid[x, y, z] = phase
            
            # Ensure at least one muscle voxel (validation requirement)
            if np.sum(material_grid == 2) == 0:
                # Add a muscle voxel at center
                mid_x, mid_y, mid_z = self.voxel_size_x // 2, self.voxel_size_y // 2, self.voxel_size_z // 2
                material_grid[mid_x, mid_y, mid_z] = 2
                phase_grid[mid_x, mid_y, mid_z] = 0.0
            
            # Ensure minimum density
            num_voxels = np.sum(material_grid > 0)
            min_required = int(np.prod(material_grid.shape) * self.min_percent_full)
            if num_voxels < min_required:
                # Fill some empty voxels to meet minimum
                empty_positions = np.argwhere(material_grid == 0)
                num_to_fill = min_required - num_voxels
                if len(empty_positions) > 0:
                    selected = empty_positions[:num_to_fill]
                    for pos in selected:
                        material_grid[tuple(pos)] = 1  # Fill with passive material
            
            # Random position in world
            max_pos = self.world_size - max(self.voxel_size_x, self.voxel_size_y, self.voxel_size_z)
            position = np.array([
                random.uniform(0, max_pos),
                random.uniform(0, max_pos),
                random.uniform(0, max_pos)
            ])
            
            xenobot = {
                'id': bot_id,
                'material_grid': material_grid,
                'phase_grid': phase_grid,
                'cppn': cppn,
                'position': position,
                'velocity': np.zeros(3, dtype=float),
                'rotation': np.zeros(3, dtype=float),  # Euler angles
                'angular_velocity': np.zeros(3, dtype=float)
            }
            self.xenobots.append(xenobot)
    
    def _is_valid_xenobot(self, xenobot: Dict) -> bool:
        """Check if xenobot configuration is valid (like phenotype.is_valid() in actual system)"""
        material_grid = xenobot['material_grid']
        
        # Check for NaN values
        if np.isnan(xenobot['phase_grid']).any():
            return False
        
        # Check minimum percent full
        num_voxels = np.sum(material_grid > 0)
        min_required = int(np.prod(material_grid.shape) * self.min_percent_full)
        if num_voxels < min_required:
            return False
        
        # Check at least one muscle voxel
        if np.sum(material_grid == 2) == 0:
            return False
        
        return True
    
    def _calculate_temperature(self, t: float, phase_offset: float) -> float:
        """Calculate temperature at time t with phase offset
        
        Temperature oscillates: T = T_base + T_amp * sin(2π * freq * t + phase_offset)
        """
        return self.temp_base + self.temp_amp * np.sin(2 * np.pi * self.temp_freq * t + phase_offset)
    
    def _calculate_muscle_contraction(self, temperature: float, base_length: float) -> float:
        """Calculate muscle contraction based on temperature
        
        Simplified model: muscles contract when temperature increases
        """
        # Simplified: contraction proportional to temperature deviation from base
        temp_deviation = (temperature - self.temp_base) / self.temp_amp
        contraction_factor = 1.0 - 0.1 * temp_deviation  # Up to 10% contraction
        return base_length * max(0.9, min(1.1, contraction_factor))
    
    def _calculate_forces(self, xenobot: Dict) -> Tuple[np.ndarray, np.ndarray]:
        """Calculate forces and torques on xenobot
        
        Simplified physics: muscles contract based on temperature, creating forces
        """
        material_grid = xenobot['material_grid']
        phase_grid = xenobot['phase_grid']
        
        # Calculate temperature for each muscle voxel
        total_force = np.zeros(3)
        total_torque = np.zeros(3)
        
        # Center of mass
        muscle_positions = np.argwhere(material_grid == 2)
        if len(muscle_positions) == 0:
            return total_force, total_torque
        
        com = np.mean(muscle_positions, axis=0)
        
        # Calculate forces from each muscle voxel
        for pos in muscle_positions:
            x, y, z = pos
            phase_offset = phase_grid[x, y, z]
            temperature = self._calculate_temperature(self.time, phase_offset)
            
            # Simplified: muscle contracts along a direction based on phase
            # In actual system, this would be more complex with VoxCad physics
            direction = np.array([
                np.cos(phase_offset),
                np.sin(phase_offset),
                0.0  # Simplified to 2D plane
            ])
            
            # Force magnitude based on contraction
            contraction = self._calculate_muscle_contraction(temperature, 1.0)
            force_magnitude = (1.0 - contraction) * 0.01  # Small force
            
            force = direction * force_magnitude
            total_force += force
            
            # Torque (simplified)
            r = np.array([x, y, z]) - com
            total_torque += np.cross(r, force)
        
        return total_force, total_torque
    
    def step(self):
        """Perform one step of Xenobots simulation"""
        dt = 0.01  # Small time step
        self.time += dt
        
        for xenobot in self.xenobots:
            # Calculate forces from muscle contractions
            force, torque = self._calculate_forces(xenobot)
            
            # Update velocity (with damping)
            damping = 0.95
            xenobot['velocity'] = xenobot['velocity'] * damping + force * dt
            
            # Update angular velocity
            xenobot['angular_velocity'] = xenobot['angular_velocity'] * damping + torque * dt * 0.1
            
            # Update position
            xenobot['position'] += xenobot['velocity'] * dt
            
            # Update rotation (simplified Euler integration)
            xenobot['rotation'] += xenobot['angular_velocity'] * dt
            
            # Keep in bounds
            xenobot['position'] = np.clip(xenobot['position'], 0, self.world_size)
        
        # Xenobot-xenobot interactions (collision/repulsion)
        for i, bot1 in enumerate(self.xenobots):
            for bot2 in self.xenobots[i+1:]:
                distance = np.linalg.norm(bot1['position'] - bot2['position'])
                interaction_range = max(self.voxel_size_x, self.voxel_size_y, self.voxel_size_z) * 1.5
                
                if distance < interaction_range:
                    # Repulsion between xenobots
                    direction = (bot1['position'] - bot2['position']) / (distance + 1e-6)
                    repulsion_force = 0.001 * direction
                    
                    bot1['velocity'] += repulsion_force * dt
                    bot2['velocity'] -= repulsion_force * dt
        
        # Mutation (based on mutation.py) - only if enabled
        if self.enable_mutations:
            for xenobot in self.xenobots:
                if random.random() < self.mutation_rate * dt:
                    self._mutate_xenobot(xenobot)
    
    def apply_mutations(self):
        """Apply mutations: additional mutations beyond those in step()"""
        # Mutations are already handled in step() when enable_mutations is True
        # This method exists for consistency but doesn't add extra mutations
        pass
    
    def _mutate_xenobot(self, xenobot: Dict):
        """Mutate xenobot CPPN and regenerate structure"""
        mutation_counter = 0
        done = False
        
        while not done and mutation_counter < 100:
            mutation_counter += 1
            candidate = copy.deepcopy(xenobot)
            
            # Mutate CPPN
            candidate['cppn'].mutate(mutation_rate=0.1)
            
            # Regenerate structure
            material_grid = np.zeros((self.voxel_size_x, self.voxel_size_y, self.voxel_size_z), dtype=np.int32)
            phase_grid = np.zeros((self.voxel_size_x, self.voxel_size_y, self.voxel_size_z), dtype=np.float32)
            
            cx = self.voxel_size_x / 2.0
            cy = self.voxel_size_y / 2.0
            cz = self.voxel_size_z / 2.0
            
            for x in range(self.voxel_size_x):
                for y in range(self.voxel_size_y):
                    for z in range(self.voxel_size_z):
                        phase, material = candidate['cppn'].query(x, y, z, cx, cy, cz)
                        material_grid[x, y, z] = material
                        phase_grid[x, y, z] = phase
            
            # Ensure at least one muscle
            if np.sum(material_grid == 2) == 0:
                mid_x, mid_y, mid_z = self.voxel_size_x // 2, self.voxel_size_y // 2, self.voxel_size_z // 2
                material_grid[mid_x, mid_y, mid_z] = 2
                phase_grid[mid_x, mid_y, mid_z] = 0.0
            
            # Ensure minimum density
            num_voxels = np.sum(material_grid > 0)
            min_required = int(np.prod(material_grid.shape) * self.min_percent_full)
            if num_voxels < min_required:
                empty_positions = np.argwhere(material_grid == 0)
                num_to_fill = min_required - num_voxels
                if len(empty_positions) > 0:
                    selected = empty_positions[:num_to_fill]
                    for pos in selected:
                        material_grid[tuple(pos)] = 1
            
            candidate['material_grid'] = material_grid
            candidate['phase_grid'] = phase_grid
            
            # Validate
            if self._is_valid_xenobot(candidate):
                done = True
                xenobot['material_grid'] = candidate['material_grid']
                xenobot['phase_grid'] = candidate['phase_grid']
                xenobot['cppn'] = candidate['cppn']
    
    def get_state(self) -> Dict[str, Any]:
        """Get current simulation state"""
        return {
            'xenobots': [
                {
                    'id': bot['id'],
                    'position': bot['position'].copy(),
                    'velocity': bot['velocity'].copy(),
                    'num_voxels': int(np.sum(bot['material_grid'] > 0)),
                    'num_muscle_voxels': int(np.sum(bot['material_grid'] == 2)),
                    'num_passive_voxels': int(np.sum(bot['material_grid'] == 1)),
                    'density': float(np.sum(bot['material_grid'] > 0)) / np.prod(bot['material_grid'].shape)
                }
                for bot in self.xenobots
            ],
            'num_xenobots': len(self.xenobots),
            'time': self.time
        }
    
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of xenobot configuration"""
        if not self.xenobots:
            return 0.0
        
        # Calculate entropy based on voxel material distribution
        all_materials = []
        for xenobot in self.xenobots:
            materials = xenobot['material_grid'].flatten()
            all_materials.extend(materials[materials > 0])  # Only count non-empty
        
        if not all_materials:
            return 0.0
        
        unique, counts = np.unique(all_materials, return_counts=True)
        probs = counts / len(all_materials)
        entropy = -np.sum(probs * np.log2(probs + 1e-10))
        
        return entropy
