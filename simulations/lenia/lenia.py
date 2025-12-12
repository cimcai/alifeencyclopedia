"""Lenia - Continuous cellular automaton with smooth kernels"""

import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.signal import fftconvolve
from ..base import BaseSimulation
from typing import Dict, Any, Optional


class Lenia(BaseSimulation):
    """Lenia - Continuous cellular automaton with smooth growth functions"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Lenia simulation
        
        Args:
            config: Configuration dictionary with keys:
                - width: Grid width (default: 100)
                - height: Grid height (default: 100)
                - mu: Growth function center (default: 0.15)
                - sigma: Growth function width (default: 0.015)
                - kernel_size: Size of interaction kernel (default: 13)
                - dt: Time step (default: 0.1)
                - initial_state: Initial grid state or None for random
        """
        super().__init__(config)
        self.width = self.config.get('width', 100)
        self.height = self.config.get('height', 100)
        self.mu = self.config.get('mu', 0.15)
        self.sigma = self.config.get('sigma', 0.015)
        self.kernel_size = self.config.get('kernel_size', 13)
        self.dt = self.config.get('dt', 0.1)
        
        self.grid = None
        self.kernel = None
        
        self.initialize()
    
    def initialize(self):
        """Initialize grid and kernel"""
        if 'initial_state' in self.config:
            self.grid = self.config['initial_state'].copy().astype(float)
            if self.grid.shape != (self.height, self.width):
                raise ValueError(f"Initial state shape mismatch")
        else:
            # Random initialization
            self.grid = np.random.random((self.height, self.width)).astype(float)
        
        # Create smooth interaction kernel
        self.kernel = self._create_kernel()
    
    def _create_kernel(self) -> np.ndarray:
        """Create smooth interaction kernel"""
        size = self.kernel_size
        center = size // 2
        
        # Create distance matrix
        y, x = np.ogrid[:size, :size]
        distances = np.sqrt((x - center)**2 + (y - center)**2)
        
        # Normalize distances to [0, 1]
        max_dist = np.sqrt(2 * center**2)
        normalized_dist = distances / max_dist
        
        # Create smooth kernel using Gaussian-like function
        kernel = np.exp(-(normalized_dist**2) / (2 * 0.3**2))
        kernel[center, center] = 0  # No self-interaction
        
        # Normalize
        kernel = kernel / np.sum(kernel)
        
        return kernel
    
    def _growth_function(self, u: np.ndarray) -> np.ndarray:
        """
        Growth function: smooth bell curve
        
        Args:
            u: Input values
        
        Returns:
            Growth rates
        """
        # Bell curve: exp(-((u - mu) / sigma)^2)
        growth = np.exp(-((u - self.mu) / self.sigma)**2)
        return growth
    
    def step(self):
        """Perform one step of Lenia"""
        # Convolve with kernel to get local averages
        convolved = fftconvolve(self.grid, self.kernel, mode='same')
        
        # Apply growth function
        growth = self._growth_function(convolved)
        
        # Update grid
        self.grid = np.clip(self.grid + self.dt * growth, 0, 1)
    
    def apply_mutations(self):
        """Apply mutations: add small random noise to grid values"""
        if not self.enable_mutations or self.mutation_rate <= 0:
            return
        
        # Add small random noise to grid values
        noise_scale = self.mutation_rate * 0.1  # Small noise relative to [0,1] range
        noise = np.random.normal(0, noise_scale, self.grid.shape)
        self.grid = np.clip(self.grid + noise, 0, 1)
    
    def get_state(self) -> np.ndarray:
        """Get current grid state"""
        return self.grid.copy()
    
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of current state"""
        # Discretize for entropy calculation
        bins = 50
        hist, _ = np.histogram(self.grid.flatten(), bins=bins)
        hist = hist[hist > 0]
        probs = hist / hist.sum()
        
        entropy = -np.sum(probs * np.log2(probs + 1e-10))
        return entropy

