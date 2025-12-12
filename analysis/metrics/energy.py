"""Energy consumption estimation and tracking"""

import numpy as np
import psutil
from typing import Dict, Any, List, Optional


class EnergyMetrics:
    """Energy consumption estimation based on computational load"""
    
    def __init__(self, cpu_freq_ghz: Optional[float] = None):
        """
        Initialize energy metrics estimator
        
        Args:
            cpu_freq_ghz: CPU frequency in GHz (if None, will estimate)
        """
        self.cpu_freq_ghz = cpu_freq_ghz or self._estimate_cpu_freq()
        
        # Energy model parameters (rough estimates)
        # CPU power consumption per GHz (Watts)
        self.cpu_power_per_ghz = 1.0  # Rough estimate: 1W per GHz
        
        # Memory access energy (Joules per access)
        self.memory_access_energy_j = 1e-9  # 1 nJ per access
        
        # Base system power (Watts)
        self.base_power_w = 10.0
    
    def _estimate_cpu_freq(self) -> float:
        """Estimate CPU frequency"""
        cpu_freq = psutil.cpu_freq()
        if cpu_freq and cpu_freq.current:
            return cpu_freq.current / 1000  # Convert MHz to GHz
        return 3.0  # Default assumption
    
    def estimate_cpu_energy(self, cpu_time_seconds: float, 
                           cpu_utilization: float = 1.0) -> float:
        """
        Estimate CPU energy consumption
        
        Args:
            cpu_time_seconds: CPU time in seconds
            cpu_utilization: CPU utilization fraction (0-1)
        
        Returns:
            Energy in Joules
        """
        # Power = base_power + cpu_power_per_ghz * freq * utilization
        cpu_power_w = self.cpu_power_per_ghz * self.cpu_freq_ghz * cpu_utilization
        total_power_w = self.base_power_w + cpu_power_w
        
        # Energy = Power * Time
        energy_j = total_power_w * cpu_time_seconds
        
        return energy_j
    
    def estimate_memory_energy(self, num_accesses: int) -> float:
        """
        Estimate memory access energy
        
        Args:
            num_accesses: Number of memory accesses
        
        Returns:
            Energy in Joules
        """
        return num_accesses * self.memory_access_energy_j
    
    def estimate_instruction_energy(self, num_instructions: int, 
                                    instruction_type: str = 'average') -> float:
        """
        Estimate energy for instruction execution
        
        Args:
            num_instructions: Number of instructions
            instruction_type: 'average', 'arithmetic', 'memory', 'branch'
        
        Returns:
            Energy in Joules
        """
        # Energy per instruction (picojoules)
        energy_per_instruction_pj = {
            'average': 100,  # 100 pJ average
            'arithmetic': 50,
            'memory': 200,
            'branch': 30
        }
        
        energy_pj = energy_per_instruction_pj.get(instruction_type, 100)
        energy_j = num_instructions * energy_pj * 1e-12  # Convert pJ to J
        
        return energy_j
    
    def estimate_total_energy(self, cpu_time: float, 
                            memory_accesses: Optional[int] = None,
                            instructions: Optional[int] = None,
                            cpu_utilization: float = 1.0) -> Dict[str, float]:
        """
        Estimate total energy consumption
        
        Returns:
            Dictionary with energy breakdown
        """
        cpu_energy = self.estimate_cpu_energy(cpu_time, cpu_utilization)
        
        memory_energy = 0.0
        if memory_accesses:
            memory_energy = self.estimate_memory_energy(memory_accesses)
        
        instruction_energy = 0.0
        if instructions:
            instruction_energy = self.estimate_instruction_energy(instructions)
        
        total_energy = cpu_energy + memory_energy + instruction_energy
        
        return {
            'cpu_energy_j': cpu_energy,
            'memory_energy_j': memory_energy,
            'instruction_energy_j': instruction_energy,
            'total_energy_j': total_energy,
            'cpu_time_s': cpu_time
        }
    
    def estimate_energy_efficiency(self, work_done: float, energy_j: float) -> float:
        """
        Calculate energy efficiency (work per joule)
        
        Args:
            work_done: Measure of work (e.g., operations, steps)
            energy_j: Energy consumed in Joules
        
        Returns:
            Efficiency (work per joule)
        """
        if energy_j == 0:
            return float('inf')
        return work_done / energy_j
    
    def aggregate_energy_metrics(self, energy_list: List[Dict[str, float]]) -> Dict[str, Any]:
        """Aggregate energy metrics from multiple measurements"""
        if not energy_list:
            return {}
        
        total_energies = [e.get('total_energy_j', 0) for e in energy_list]
        cpu_energies = [e.get('cpu_energy_j', 0) for e in energy_list]
        
        return {
            'total_energy_j': sum(total_energies),
            'avg_energy_j': np.mean(total_energies),
            'max_energy_j': max(total_energies),
            'min_energy_j': min(total_energies),
            'std_energy_j': np.std(total_energies),
            'total_cpu_energy_j': sum(cpu_energies),
            'avg_cpu_energy_j': np.mean(cpu_energies),
            'num_measurements': len(energy_list)
        }

