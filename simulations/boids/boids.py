"""Boids - flocking behavior simulation"""

import numpy as np
from ..base import BaseSimulation
from typing import Dict, Any, Optional, Tuple


class Boids(BaseSimulation):
    """Boids simulation - emergent flocking behavior"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Boids simulation
        
        Args:
            config: Configuration dictionary with keys:
                - num_boids: Number of boids (default: 50)
                - width: World width (default: 800)
                - height: World height (default: 600)
                - depth: World depth for 3D (default: None for 2D)
                - alignment: Alignment force weight (default: 0.05)
                - cohesion: Cohesion force weight (default: 0.05)
                - separation: Separation force weight (default: 0.1)
                - separation_distance: Distance for separation (default: 25)
                - max_speed: Maximum speed (default: 4)
                - max_force: Maximum steering force (default: 0.1)
        """
        super().__init__(config)
        self.num_boids = self.config.get('num_boids', 50)
        self.width = self.config.get('width', 800)
        self.height = self.config.get('height', 600)
        self.depth = self.config.get('depth', None)
        self.is_3d = self.depth is not None
        
        # Force weights
        self.alignment_weight = self.config.get('alignment', 0.05)
        self.cohesion_weight = self.config.get('cohesion', 0.05)
        self.separation_weight = self.config.get('separation', 0.1)
        self.separation_distance = self.config.get('separation_distance', 25)
        
        # Constraints
        self.max_speed = self.config.get('max_speed', 4)
        self.max_force = self.config.get('max_force', 0.1)
        
        # Boid data: positions and velocities
        self.positions = None
        self.velocities = None
        
        self.initialize()
    
    def initialize(self):
        """Initialize boids with random positions and velocities"""
        if self.is_3d:
            self.positions = np.random.random((self.num_boids, 3)) * np.array([self.width, self.height, self.depth])
            self.velocities = (np.random.random((self.num_boids, 3)) - 0.5) * 2 * self.max_speed
        else:
            self.positions = np.random.random((self.num_boids, 2)) * np.array([self.width, self.height])
            self.velocities = (np.random.random((self.num_boids, 2)) - 0.5) * 2 * self.max_speed
    
    def step(self):
        """Perform one step of Boids simulation"""
        # Calculate forces
        alignment = self._calculate_alignment()
        cohesion = self._calculate_cohesion()
        separation = self._calculate_separation()
        
        # Apply forces
        acceleration = (self.alignment_weight * alignment +
                       self.cohesion_weight * cohesion +
                       self.separation_weight * separation)
        
        # Limit acceleration
        acceleration = self._limit_magnitude(acceleration, self.max_force)
        
        # Update velocities
        self.velocities += acceleration
        self.velocities = self._limit_magnitude(self.velocities, self.max_speed)
        
        # Update positions
        self.positions += self.velocities
        
        # Wrap around boundaries
        if self.is_3d:
            self.positions[:, 0] = self.positions[:, 0] % self.width
            self.positions[:, 1] = self.positions[:, 1] % self.height
            self.positions[:, 2] = self.positions[:, 2] % self.depth
        else:
            self.positions[:, 0] = self.positions[:, 0] % self.width
            self.positions[:, 1] = self.positions[:, 1] % self.height
    
    def apply_mutations(self):
        """Apply mutations: add small random perturbations to positions and velocities"""
        if not self.enable_mutations or self.mutation_rate <= 0:
            return
        
        # Add small random perturbations to velocities (representing environmental noise)
        noise_scale = self.mutation_rate * self.max_speed
        if self.is_3d:
            noise = np.random.normal(0, noise_scale, (self.num_boids, 3))
        else:
            noise = np.random.normal(0, noise_scale, (self.num_boids, 2))
        
        self.velocities += noise
        self.velocities = self._limit_magnitude(self.velocities, self.max_speed)
    
    def _calculate_alignment(self) -> np.ndarray:
        """Calculate alignment force (steer towards average heading of neighbors)"""
        neighbor_count = np.zeros(self.num_boids)  # 1D array for counts
        sum_velocities = np.zeros_like(self.velocities)
        
        for i in range(self.num_boids):
            distances = np.linalg.norm(self.positions - self.positions[i], axis=1)
            neighbors = (distances > 0) & (distances < 50)  # Neighbor radius
            
            if np.any(neighbors):
                sum_velocities[i] = np.sum(self.velocities[neighbors], axis=0)
                neighbor_count[i] = np.sum(neighbors)
        
        # Avoid division by zero
        mask = neighbor_count > 0
        alignment = np.zeros_like(self.velocities)
        if np.any(mask):
            alignment[mask] = sum_velocities[mask] / neighbor_count[mask, np.newaxis]
            alignment[mask] = self._normalize(alignment[mask]) * self.max_speed
            alignment[mask] -= self.velocities[mask]
        
        return alignment
    
    def _calculate_cohesion(self) -> np.ndarray:
        """Calculate cohesion force (steer towards average position of neighbors)"""
        neighbor_count = np.zeros(self.num_boids)  # 1D array for counts
        sum_positions = np.zeros_like(self.positions)
        
        for i in range(self.num_boids):
            distances = np.linalg.norm(self.positions - self.positions[i], axis=1)
            neighbors = (distances > 0) & (distances < 50)  # Neighbor radius
            
            if np.any(neighbors):
                sum_positions[i] = np.sum(self.positions[neighbors], axis=0)
                neighbor_count[i] = np.sum(neighbors)
        
        # Avoid division by zero
        mask = neighbor_count > 0
        cohesion = np.zeros_like(self.positions)
        if np.any(mask):
            cohesion[mask] = sum_positions[mask] / neighbor_count[mask, np.newaxis]
            cohesion[mask] -= self.positions[mask]
            cohesion[mask] = self._normalize(cohesion[mask]) * self.max_speed
            cohesion[mask] -= self.velocities[mask]
        
        return cohesion
    
    def _calculate_separation(self) -> np.ndarray:
        """Calculate separation force (steer to avoid crowding neighbors)"""
        separation = np.zeros_like(self.positions)
        
        for i in range(self.num_boids):
            distances = np.linalg.norm(self.positions - self.positions[i], axis=1)
            neighbors = (distances > 0) & (distances < self.separation_distance)
            
            if np.any(neighbors):
                diff = self.positions[i] - self.positions[neighbors]
                # Weight by inverse distance
                distances_neighbors = distances[neighbors]
                diff = diff / (distances_neighbors[:, np.newaxis] + 1e-6)
                separation[i] = np.sum(diff, axis=0)
        
        separation = self._normalize(separation) * self.max_speed
        separation -= self.velocities
        
        return separation
    
    def _normalize(self, vectors: np.ndarray) -> np.ndarray:
        """Normalize vectors to unit length"""
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        norms[norms == 0] = 1  # Avoid division by zero
        return vectors / norms
    
    def _limit_magnitude(self, vectors: np.ndarray, max_mag: float) -> np.ndarray:
        """Limit vector magnitudes"""
        norms = np.linalg.norm(vectors, axis=1, keepdims=True)
        mask = (norms > max_mag).flatten()  # Flatten mask to 1D for indexing
        if np.any(mask):
            vectors[mask] = (vectors[mask].T / norms[mask].flatten()).T * max_mag
        return vectors
    
    def get_state(self) -> Dict[str, np.ndarray]:
        """Get current simulation state"""
        return {
            'positions': self.positions.copy(),
            'velocities': self.velocities.copy()
        }
    
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of current state"""
        # Discretize positions into bins for entropy calculation
        if self.is_3d:
            bins = 20
            pos_flat = self.positions.flatten()
        else:
            bins = 20
            pos_flat = self.positions.flatten()
        
        # Normalize positions to [0, 1]
        if self.is_3d:
            normalized = self.positions / np.array([self.width, self.height, self.depth])
            hist, _ = np.histogramdd(normalized, bins=bins)
        else:
            normalized = self.positions / np.array([self.width, self.height])
            # Use 2D histogram for 2D case
            hist, _, _ = np.histogram2d(normalized[:, 0], normalized[:, 1], bins=bins)
        hist = hist.flatten()
        hist = hist[hist > 0]  # Remove zero bins
        probs = hist / hist.sum()
        
        entropy = -np.sum(probs * np.log2(probs + 1e-10))
        return entropy

