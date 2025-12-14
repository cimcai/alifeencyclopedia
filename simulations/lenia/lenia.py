"""Lenia - Continuous cellular automaton with smooth kernels

Implements Lenia with support for multiple kernels and species (multichannel).
Original: Chan, B. W.-C. (2019). Lenia - Biology of Artificial Life.

Reference: Chan, B. W.-C. (2019). Lenia - Biology of Artificial Life.
Complex Systems, 28(3), 251-286.
"""

import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.signal import fftconvolve
from ..base import BaseSimulation
from typing import Dict, Any, Optional, List, Tuple


class Lenia(BaseSimulation):
    """Lenia - Continuous cellular automaton with smooth growth functions
    
    Supports multiple species with different kernels and growth functions
    (multichannel Lenia as described in Chan 2019).
    """
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Lenia simulation
        
        Args:
            config: Configuration dictionary with keys:
                - width: Grid width (default: 100)
                - height: Grid height (default: 100)
                - mu: Growth function center (default: 0.15) - single species
                - sigma: Growth function width (default: 0.015) - single species
                - kernel_size: Size of interaction kernel (default: 13)
                - dt: Time step (default: 0.1)
                - initial_state: Initial grid state or None for random
                - num_species: Number of species (default: 1, for multi-species)
                - species_configs: List of species configs for multi-species mode
                  Each config: {'mu': 0.15, 'sigma': 0.015, 'kernel_type': 'circular', ...}
                - use_multichannel: Enable multichannel (multi-species) mode (default: False)
        """
        super().__init__(config)
        self.width = self.config.get('width', 100)
        self.height = self.config.get('height', 100)
        self.dt = self.config.get('dt', 0.1)
        self.kernel_size = self.config.get('kernel_size', 13)
        
        # Multi-species support
        self.use_multichannel = self.config.get('use_multichannel', False)
        self.num_species = self.config.get('num_species', 1)
        self.species_configs = self.config.get('species_configs', None)
        
        if self.use_multichannel:
            # Multi-species mode: multiple grids, kernels, and growth functions
            self.grids = None  # List of grids, one per species
            self.kernels = None  # List of kernels, one per species
            self.mus = None  # List of mu values
            self.sigmas = None  # List of sigma values
        else:
            # Single-species mode (backward compatible)
            self.mu = self.config.get('mu', 0.15)
            self.sigma = self.config.get('sigma', 0.015)
            self.grid = None
            self.kernel = None
        
        self.initialize()
    
    def initialize(self):
        """Initialize grid(s) and kernel(s)"""
        if self.use_multichannel:
            self._initialize_multichannel()
        else:
            self._initialize_single_species()
    
    def _initialize_single_species(self):
        """Initialize single-species mode (backward compatible)"""
        if 'initial_state' in self.config:
            self.grid = self.config['initial_state'].copy().astype(float)
            if self.grid.shape != (self.height, self.width):
                raise ValueError(f"Initial state shape mismatch")
        else:
            # Random initialization
            self.grid = np.random.random((self.height, self.width)).astype(float)
        
        # Create smooth interaction kernel
        self.kernel = self._create_kernel('circular')
    
    def _initialize_multichannel(self):
        """Initialize multi-species (multichannel) mode"""
        # Initialize species configurations
        if self.species_configs is None:
            # Generate default configs for each species
            self.species_configs = []
            for i in range(self.num_species):
                # Vary parameters for different species
                mu = 0.1 + (i * 0.1) % 0.3  # Vary mu between 0.1 and 0.4
                sigma = 0.01 + (i * 0.005) % 0.02  # Vary sigma
                kernel_type = ['circular', 'toroidal', 'annular'][i % 3]
                self.species_configs.append({
                    'mu': mu,
                    'sigma': sigma,
                    'kernel_type': kernel_type,
                    'kernel_size': self.kernel_size
                })
        
        # Initialize grids (one per species)
        self.grids = []
        self.kernels = []
        self.mus = []
        self.sigmas = []
        
        for i, species_config in enumerate(self.species_configs):
            # Initialize grid for this species
            if 'initial_state' in self.config:
                grid = self.config['initial_state'].copy().astype(float)
                if grid.shape != (self.height, self.width):
                    raise ValueError(f"Initial state shape mismatch")
            else:
                # Random initialization (can be different per species)
                grid = np.random.random((self.height, self.width)).astype(float) * 0.5
            self.grids.append(grid)
            
            # Create kernel for this species
            kernel_type = species_config.get('kernel_type', 'circular')
            kernel_size = species_config.get('kernel_size', self.kernel_size)
            kernel = self._create_kernel(kernel_type, kernel_size)
            self.kernels.append(kernel)
            
            # Store growth function parameters
            self.mus.append(species_config.get('mu', 0.15))
            self.sigmas.append(species_config.get('sigma', 0.015))
    
    def _create_kernel(self, kernel_type: str = 'circular', kernel_size: Optional[int] = None) -> np.ndarray:
        """Create smooth interaction kernel
        
        Args:
            kernel_type: Type of kernel - 'circular', 'toroidal', 'annular'
            kernel_size: Size of kernel (default: self.kernel_size)
        
        Returns:
            Kernel array
        """
        size = kernel_size if kernel_size is not None else self.kernel_size
        center = size // 2
        
        # Create distance matrix
        y, x = np.ogrid[:size, :size]
        distances = np.sqrt((x - center)**2 + (y - center)**2)
        
        # Normalize distances to [0, 1]
        max_dist = np.sqrt(2 * center**2)
        normalized_dist = distances / max_dist
        
        if kernel_type == 'circular':
            # Circular kernel: Gaussian-like function
            kernel = np.exp(-(normalized_dist**2) / (2 * 0.3**2))
        
        elif kernel_type == 'toroidal':
            # Toroidal kernel: Ring-like structure
            # Create ring at specific radius
            ring_radius = 0.5
            ring_width = 0.1
            kernel = np.exp(-((normalized_dist - ring_radius)**2) / (2 * ring_width**2))
        
        elif kernel_type == 'annular':
            # Annular kernel: Multiple rings
            kernel = np.zeros((size, size))
            for ring_radius in [0.3, 0.6]:
                ring_width = 0.08
                kernel += np.exp(-((normalized_dist - ring_radius)**2) / (2 * ring_width**2))
            kernel = kernel / np.max(kernel) if np.max(kernel) > 0 else kernel
        
        else:
            # Default: circular
            kernel = np.exp(-(normalized_dist**2) / (2 * 0.3**2))
        
        kernel[center, center] = 0  # No self-interaction
        
        # Normalize
        if np.sum(kernel) > 0:
            kernel = kernel / np.sum(kernel)
        
        return kernel
    
    def _growth_function(self, u: np.ndarray, mu: float, sigma: float) -> np.ndarray:
        """
        Growth function: smooth bell curve
        
        Args:
            u: Input values
            mu: Growth function center
            sigma: Growth function width
        
        Returns:
            Growth rates
        """
        # Bell curve: exp(-((u - mu) / sigma)^2)
        growth = np.exp(-((u - mu) / sigma)**2)
        return growth
    
    def step(self):
        """Perform one step of Lenia"""
        if self.use_multichannel:
            self._step_multichannel()
        else:
            self._step_single_species()
    
    def _step_single_species(self):
        """Step for single-species mode (backward compatible)"""
        # Convolve with kernel to get local averages
        convolved = fftconvolve(self.grid, self.kernel, mode='same')
        
        # Apply growth function
        growth = self._growth_function(convolved, self.mu, self.sigma)
        
        # Update grid
        self.grid = np.clip(self.grid + self.dt * growth, 0, 1)
    
    def _step_multichannel(self):
        """Step for multi-species (multichannel) mode"""
        # Update each species independently
        for i in range(self.num_species):
            grid = self.grids[i]
            kernel = self.kernels[i]
            mu = self.mus[i]
            sigma = self.sigmas[i]
            
            # Convolve with species-specific kernel
            convolved = fftconvolve(grid, kernel, mode='same')
            
            # Apply species-specific growth function
            growth = self._growth_function(convolved, mu, sigma)
            
            # Update grid
            self.grids[i] = np.clip(grid + self.dt * growth, 0, 1)
        
        # Optional: Species interactions (can be added)
        # For now, species evolve independently but share the same space
        # In advanced Lenia, species can interact through channel coupling
    
    def apply_mutations(self):
        """Apply mutations: add small random noise to grid values"""
        if not self.enable_mutations or self.mutation_rate <= 0:
            return
        
        if self.use_multichannel:
            # Apply mutations to all species
            for i in range(self.num_species):
                noise_scale = self.mutation_rate * 0.1
                noise = np.random.normal(0, noise_scale, self.grids[i].shape)
                self.grids[i] = np.clip(self.grids[i] + noise, 0, 1)
        else:
            # Single-species mode
            noise_scale = self.mutation_rate * 0.1
            noise = np.random.normal(0, noise_scale, self.grid.shape)
            self.grid = np.clip(self.grid + noise, 0, 1)
    
    def get_state(self) -> np.ndarray:
        """Get current grid state
        
        Returns:
            Single grid (single-species) or combined grid (multi-species)
        """
        if self.use_multichannel:
            # Combine all species grids (sum or average)
            combined = np.zeros((self.height, self.width))
            for grid in self.grids:
                combined += grid
            # Normalize to [0, 1]
            combined = np.clip(combined / self.num_species, 0, 1)
            return combined
        else:
            return self.grid.copy()
    
    def get_species_state(self, species_index: int) -> np.ndarray:
        """Get state of a specific species (multichannel mode only)
        
        Args:
            species_index: Index of species (0 to num_species-1)
        
        Returns:
            Grid state for specified species
        """
        if not self.use_multichannel:
            return self.grid.copy()
        if 0 <= species_index < self.num_species:
            return self.grids[species_index].copy()
        raise ValueError(f"Invalid species index: {species_index}")
    
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of current state"""
        state = self.get_state()
        
        # Discretize for entropy calculation
        bins = 50
        hist, _ = np.histogram(state.flatten(), bins=bins)
        hist = hist[hist > 0]
        probs = hist / hist.sum()
        
        entropy = -np.sum(probs * np.log2(probs + 1e-10))
        return entropy

