"""Computational load metrics"""

import time
import psutil
import os
import numpy as np
from typing import Dict, Any, List, Optional
import cProfile
import pstats
import io


class ComputationalMetrics:
    """Computational load metrics collection and analysis"""
    
    def __init__(self):
        """Initialize computational metrics collector"""
        self.process = psutil.Process(os.getpid())
        self.initial_memory = self.process.memory_info().rss / 1024 / 1024  # MB
    
    def measure_step_time(self, func, *args, **kwargs) -> Dict[str, float]:
        """
        Measure execution time and memory for a function call
        
        Returns:
            Dictionary with 'cpu_time', 'wall_time', 'memory_delta'
        """
        start_memory = self.process.memory_info().rss / 1024 / 1024  # MB
        start_cpu = time.process_time()
        start_wall = time.perf_counter()
        
        result = func(*args, **kwargs)
        
        end_wall = time.perf_counter()
        end_cpu = time.process_time()
        end_memory = self.process.memory_info().rss / 1024 / 1024  # MB
        
        return {
            'cpu_time': end_cpu - start_cpu,
            'wall_time': end_wall - start_wall,
            'memory_delta': end_memory - start_memory,
            'result': result
        }
    
    def profile_function(self, func, *args, **kwargs) -> Dict[str, Any]:
        """
        Profile a function using cProfile
        
        Returns:
            Dictionary with profiling statistics
        """
        profiler = cProfile.Profile()
        profiler.enable()
        
        result = func(*args, **kwargs)
        
        profiler.disable()
        
        # Get statistics
        s = io.StringIO()
        stats = pstats.Stats(profiler, stream=s)
        stats.sort_stats('cumulative')
        stats.print_stats(20)  # Top 20 functions
        
        return {
            'profile_output': s.getvalue(),
            'result': result,
            'total_calls': stats.total_calls,
            'primitive_calls': stats.primitive_calls
        }
    
    def estimate_complexity(self, times: List[float], sizes: List[int]) -> Dict[str, float]:
        """
        Estimate algorithmic complexity from timing data
        
        Args:
            times: List of execution times
            sizes: List of input sizes
            
        Returns:
            Dictionary with complexity estimates
        """
        if len(times) < 2 or len(sizes) < 2:
            return {'complexity': 'insufficient_data'}
        
        # Fit to log-log space to estimate exponent
        log_times = np.log(np.array(times) + 1e-10)
        log_sizes = np.log(np.array(sizes) + 1e-10)
        
        # Linear regression in log space: log(time) = a + b * log(size)
        # b is the complexity exponent
        coeffs = np.polyfit(log_sizes, log_times, 1)
        exponent = coeffs[0]
        
        # Classify complexity
        if exponent < 0.5:
            complexity = 'O(1) or O(log n)'
        elif exponent < 1.2:
            complexity = 'O(n)'
        elif exponent < 1.8:
            complexity = 'O(n log n)'
        elif exponent < 2.2:
            complexity = 'O(n²)'
        elif exponent < 3.2:
            complexity = 'O(n³)'
        else:
            complexity = f'O(n^{exponent:.1f})'
        
        return {
            'exponent': exponent,
            'complexity': complexity,
            'coefficient': np.exp(coeffs[1])
        }
    
    def get_system_info(self) -> Dict[str, Any]:
        """Get system information for computational context"""
        cpu_freq = psutil.cpu_freq()
        return {
            'cpu_count': psutil.cpu_count(),
            'cpu_freq_mhz': cpu_freq.current if cpu_freq else None,
            'memory_total_gb': psutil.virtual_memory().total / 1024 / 1024 / 1024,
            'memory_available_gb': psutil.virtual_memory().available / 1024 / 1024 / 1024,
            'cpu_percent': psutil.cpu_percent(interval=0.1)
        }
    
    def aggregate_metrics(self, metrics_list: List[Dict[str, float]]) -> Dict[str, Any]:
        """Aggregate multiple metric measurements"""
        if not metrics_list:
            return {}
        
        cpu_times = [m.get('cpu_time', 0) for m in metrics_list]
        wall_times = [m.get('wall_time', 0) for m in metrics_list]
        memory_deltas = [m.get('memory_delta', 0) for m in metrics_list]
        
        return {
            'total_cpu_time': sum(cpu_times),
            'total_wall_time': sum(wall_times),
            'avg_cpu_time': np.mean(cpu_times),
            'avg_wall_time': np.mean(wall_times),
            'max_cpu_time': max(cpu_times),
            'max_wall_time': max(wall_times),
            'min_cpu_time': min(cpu_times),
            'min_wall_time': min(wall_times),
            'std_cpu_time': np.std(cpu_times),
            'std_wall_time': np.std(wall_times),
            'total_memory_delta': sum(memory_deltas),
            'max_memory_delta': max(memory_deltas),
            'num_measurements': len(metrics_list)
        }

