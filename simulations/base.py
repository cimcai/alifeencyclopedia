"""Base simulation class with common interface for metrics collection"""

import time
import os
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
import numpy as np

# Make psutil optional
try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False


class BaseSimulation(ABC):
    """Base class for all artificial life simulations with metrics collection"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize simulation with configuration
        
        Args:
            config: Dictionary containing simulation parameters
        """
        self.config = config or {}
        self.step_count = 0
        self.running = False
        
        # Metrics tracking
        self.metrics = {
            'computational': {
                'cpu_time': [],
                'memory_usage': [],
                'step_times': []
            },
            'energy': {
                'estimated_joules': [],
                'cpu_cycles': []
            },
            'entropy': {
                'shannon_entropy': [],
                'state_space_volume': []
            }
        }
        
        # Process tracking (optional)
        if PSUTIL_AVAILABLE:
            self.process = psutil.Process(os.getpid())
            self.initial_memory = self.process.memory_info().rss / 1024 / 1024  # MB
        else:
            self.process = None
            self.initial_memory = 0.0
        
    @abstractmethod
    def initialize(self):
        """Initialize simulation state"""
        pass
    
    @abstractmethod
    def step(self):
        """Perform one simulation step"""
        pass
    
    @abstractmethod
    def get_state(self):
        """Get current simulation state"""
        pass
    
    @abstractmethod
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of current state"""
        pass
    
    def run(self, steps: int = 1, collect_metrics: bool = True):
        """
        Run simulation for specified number of steps
        
        Args:
            steps: Number of steps to run
            collect_metrics: Whether to collect metrics during run
        """
        self.running = True
        
        for _ in range(steps):
            if collect_metrics:
                step_start_time = time.perf_counter()
            
            self.step()
            self.step_count += 1
            
            if collect_metrics:
                step_end_time = time.perf_counter()
                self._collect_metrics(step_start_time, step_end_time)
        
        self.running = False
    
    def _collect_metrics(self, step_start_time: float, step_end_time: float):
        """Collect computational, energy, and entropy metrics"""
        # Computational metrics
        step_time = step_end_time - step_start_time
        if PSUTIL_AVAILABLE and self.process:
            memory_used = self.process.memory_info().rss / 1024 / 1024 - self.initial_memory
        else:
            memory_used = 0.0
        
        self.metrics['computational']['step_times'].append(step_time)
        self.metrics['computational']['cpu_time'].append(sum(self.metrics['computational']['step_times']))
        self.metrics['computational']['memory_usage'].append(memory_used)
        
        # Energy estimation (rough approximation)
        # Assuming ~3GHz CPU, ~1W per GHz for rough estimate
        cpu_freq_ghz = 3.0  # Default assumption
        cpu_cycles = step_time * cpu_freq_ghz * 1e9
        estimated_joules = (step_time * cpu_freq_ghz * 1.0) / 1000  # Rough: 1W per GHz
        
        self.metrics['energy']['cpu_cycles'].append(cpu_cycles)
        self.metrics['energy']['estimated_joules'].append(estimated_joules)
        
        # Entropy metrics
        try:
            entropy = self.get_state_entropy()
            self.metrics['entropy']['shannon_entropy'].append(entropy)
            
            # State space volume (log of possible states)
            state_space_vol = self._estimate_state_space_volume()
            self.metrics['entropy']['state_space_volume'].append(state_space_vol)
        except Exception as e:
            # If entropy calculation fails, skip
            pass
    
    def _estimate_state_space_volume(self) -> float:
        """Estimate log of state space volume"""
        state = self.get_state()
        if isinstance(state, np.ndarray):
            # Rough estimate: log of number of possible configurations
            unique_states = len(np.unique(state))
            if unique_states > 0:
                return np.log(unique_states ** state.size)
        return 0.0
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get summary of collected metrics"""
        comp = self.metrics['computational']
        energy = self.metrics['energy']
        entropy = self.metrics['entropy']
        
        summary = {
            'total_steps': self.step_count,
            'total_cpu_time': comp['cpu_time'][-1] if comp['cpu_time'] else 0.0,
            'avg_step_time': np.mean(comp['step_times']) if comp['step_times'] else 0.0,
            'max_memory_mb': max(comp['memory_usage']) if comp['memory_usage'] else 0.0,
            'total_energy_joules': sum(energy['estimated_joules']) if energy['estimated_joules'] else 0.0,
            'avg_entropy': np.mean(entropy['shannon_entropy']) if entropy['shannon_entropy'] else 0.0,
            'final_entropy': entropy['shannon_entropy'][-1] if entropy['shannon_entropy'] else 0.0
        }
        
        return summary
    
    def reset_metrics(self):
        """Reset all collected metrics"""
        self.metrics = {
            'computational': {
                'cpu_time': [],
                'memory_usage': [],
                'step_times': []
            },
            'energy': {
                'estimated_joules': [],
                'cpu_cycles': []
            },
            'entropy': {
                'shannon_entropy': [],
                'state_space_volume': []
            }
        }
        self.step_count = 0

