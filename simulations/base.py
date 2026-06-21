"""Base simulation class with common interface for metrics collection"""

import time
import os
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List, Union
import numpy as np
from analysis.metrics.entropy import EntropyMetrics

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
        
        # Mutation configuration
        self.enable_mutations = self.config.get('enable_mutations', False)
        self.mutation_rate = self.config.get('mutation_rate', 0.001)  # Default: 0.1% per step
        
        # Metrics tracking
        self.metrics = {
            'computational': {
                'cpu_time': [],
                'memory_usage': [],
                'step_times': []
            },
            'entropy': {
                'shannon_entropy': [],
                'state_space_volume': [],
                'high_order_entropy': [],
                # Per-step flag: whether the high-order entropy sample came from
                # an input large enough for the compression-based estimate to be
                # trustworthy (see EntropyMetrics.MIN_RELIABLE_BYTES). Lets us
                # avoid reporting compression artifacts as genuine zero structure.
                'high_order_entropy_reliable': []
            }
        }
        
        # Entropy metrics calculator
        self.entropy_calculator = EntropyMetrics()
        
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
            
            # Apply mutations after step if enabled
            if self.enable_mutations:
                self.apply_mutations()
            
            if collect_metrics:
                step_end_time = time.perf_counter()
                self._collect_metrics(step_start_time, step_end_time)
        
        self.running = False
    
    def _collect_metrics(self, step_start_time: float, step_end_time: float):
        """Collect computational and entropy metrics"""
        # Computational metrics
        step_time = step_end_time - step_start_time
        if PSUTIL_AVAILABLE and self.process:
            memory_used = self.process.memory_info().rss / 1024 / 1024 - self.initial_memory
        else:
            memory_used = 0.0
        
        self.metrics['computational']['step_times'].append(step_time)
        self.metrics['computational']['cpu_time'].append(sum(self.metrics['computational']['step_times']))
        self.metrics['computational']['memory_usage'].append(memory_used)
        
        # Entropy metrics. Each sub-metric is collected independently so a
        # failure in one (e.g. a state-space overflow) cannot silently drop the
        # others -- the original coupled try/except is what caused high-order
        # entropy to be dropped (and reported as a spurious zero) for grid-based
        # simulations.
        try:
            self.metrics['entropy']['shannon_entropy'].append(self.get_state_entropy())
        except Exception:
            pass

        try:
            self.metrics['entropy']['state_space_volume'].append(
                self._estimate_state_space_volume())
        except Exception:
            pass

        try:
            high_order, hoe_reliable = self.get_high_order_entropy(return_reliability=True)
            self.metrics['entropy']['high_order_entropy'].append(high_order)
            self.metrics['entropy']['high_order_entropy_reliable'].append(hoe_reliable)
        except Exception:
            pass
    
    def _estimate_state_space_volume(self) -> float:
        """Estimate log of state space volume.

        Uses the identity log(u**n) = n * log(u). Computing ``u ** n`` directly
        overflowed float64 for even modest grids (e.g. 2**2500), which raised an
        exception that the entropy-collection block swallowed -- silently
        dropping the high-order entropy sample and producing spurious zeros.
        """
        state = self.get_state()
        if isinstance(state, np.ndarray):
            # Rough estimate: log of number of possible configurations.
            unique_states = len(np.unique(state))
            if unique_states > 0:
                return float(state.size * np.log(unique_states))
        return 0.0
    
    def _state_to_array(self, state: Any) -> np.ndarray:
        """Convert simulation state to a flat numeric array for entropy metrics.

        Recursively flattens arbitrary nested states (dicts, lists/tuples, numpy
        arrays, strings, bytes, numbers) into a single 1-D array. The previous
        implementation only handled one level of dict nesting and force-cast to
        ``uint8``; for the VM-based simulations (Tierra, Avida, BFF, Stringmol)
        ``get_state()`` returns dicts whose values are lists of creature dicts,
        which raised a ``TypeError`` -- the exception was swallowed and
        high-order entropy silently defaulted to zero. That bug, not a true
        absence of structure, is a major cause of the "zero high-order entropy"
        result.

        Values are kept as floats here; canonicalization to a consistent symbol
        alphabet happens downstream in ``to_symbol_stream``.
        """
        values: List[float] = []

        def _flatten(obj: Any) -> None:
            if obj is None:
                return
            if isinstance(obj, np.ndarray):
                values.extend(obj.ravel().astype(np.float64).tolist())
            elif isinstance(obj, (bytes, bytearray)):
                values.extend(float(b) for b in obj)
            elif isinstance(obj, str):
                values.extend(float(ord(c)) for c in obj)
            elif isinstance(obj, dict):
                for v in obj.values():
                    _flatten(v)
            elif isinstance(obj, (list, tuple, set)):
                for v in obj:
                    _flatten(v)
            elif isinstance(obj, (bool, int, float, np.integer, np.floating)):
                values.append(float(obj))
            # Anything else (custom objects, etc.) is ignored.

        if isinstance(state, np.ndarray):
            return state.ravel()

        _flatten(state)

        if not values:
            # Last-resort fallback: encode the repr as bytes so we never crash.
            try:
                return np.array([ord(c) for c in str(state)], dtype=np.float64)
            except Exception:
                return np.empty(0, dtype=np.float64)

        return np.array(values, dtype=np.float64)
    
    def get_high_order_entropy(self, return_reliability: bool = False):
        """Calculate high-order entropy of current state

        High-order entropy = Shannon entropy - normalized Kolmogorov complexity
        Captures information from relations between tokens, factoring out i.i.d. sampling.

        Args:
            return_reliability: if True, return ``(value, reliable)`` where
                ``reliable`` is False when the state is too small for the
                compression-based estimate to be trustworthy (in which case a
                near-zero value may be a measurement artifact rather than a true
                absence of high-order structure).
        """
        try:
            state = self.get_state()
            state_array = self._state_to_array(state)

            if state_array.size == 0:
                return (0.0, False) if return_reliability else 0.0

            detail = self.entropy_calculator.high_order_entropy_detailed(state_array)
            value = max(-8.0, detail['high_order_entropy'])
            if return_reliability:
                return value, detail['reliable']
            return value
        except Exception:
            # If calculation fails, return 0 (flagged unreliable).
            return (0.0, False) if return_reliability else 0.0
    
    def get_metrics_summary(self) -> Dict[str, Any]:
        """Get summary of collected metrics"""
        comp = self.metrics['computational']
        entropy = self.metrics['entropy']
        
        summary = {
            'total_steps': self.step_count,
            'total_cpu_time': comp['cpu_time'][-1] if comp['cpu_time'] else 0.0,
            'avg_step_time': np.mean(comp['step_times']) if comp['step_times'] else 0.0,
            'max_memory_mb': max(comp['memory_usage']) if comp['memory_usage'] else 0.0,
            'avg_entropy': np.mean(entropy['shannon_entropy']) if entropy['shannon_entropy'] else 0.0,
            'final_entropy': entropy['shannon_entropy'][-1] if entropy['shannon_entropy'] else 0.0,
            'avg_high_order_entropy': np.mean(entropy['high_order_entropy']) if entropy['high_order_entropy'] else 0.0,
            'final_high_order_entropy': entropy['high_order_entropy'][-1] if entropy['high_order_entropy'] else 0.0
        }

        # Reliability-aware high-order entropy: average only over samples whose
        # input was large enough for the compression-based estimate to be
        # trustworthy, and report what fraction of samples qualified. A low
        # fraction means any "zero high-order entropy" headline is dominated by
        # measurement artifacts rather than genuine absence of structure.
        hoe = entropy['high_order_entropy']
        reliable_flags = entropy.get('high_order_entropy_reliable', [])
        if hoe and reliable_flags and len(reliable_flags) == len(hoe):
            reliable_vals = [v for v, ok in zip(hoe, reliable_flags) if ok]
            summary['high_order_entropy_reliable_fraction'] = float(np.mean(reliable_flags))
            summary['avg_high_order_entropy_reliable'] = (
                float(np.mean(reliable_vals)) if reliable_vals else float('nan')
            )
        else:
            summary['high_order_entropy_reliable_fraction'] = 0.0
            summary['avg_high_order_entropy_reliable'] = float('nan')

        return summary
    
    def reset_metrics(self):
        """Reset all collected metrics"""
        self.metrics = {
            'computational': {
                'cpu_time': [],
                'memory_usage': [],
                'step_times': []
            },
            'entropy': {
                'shannon_entropy': [],
                'state_space_volume': [],
                'high_order_entropy': [],
                'high_order_entropy_reliable': []
            }
        }
        self.step_count = 0
    
    def apply_mutations(self):
        """Apply mutations to the simulation state
        
        This method should be overridden by subclasses to implement
        simulation-specific mutation logic. Called after each step()
        if enable_mutations is True.
        
        Default implementation does nothing - subclasses should override.
        """
        pass

    def perturb(self, rng: np.random.RandomState) -> bool:
        """Apply a minimal single-site perturbation to the current state.

        Used by damage-spreading analyses: flip exactly one element of the
        state to a guaranteed-different value, then let the dynamics decide how
        far the perturbation propagates. The default implementation perturbs one
        cell of the dominant ``ndarray`` attribute (the system's "state grid").
        Subclasses whose state lives in Python objects rather than a single
        array (e.g. populations of programs or strings) should override this.

        Args:
            rng: a seeded ``np.random.RandomState`` for reproducible site choice.

        Returns:
            True if a change was actually made, False if no perturbable state
            was found (in which case damage spreading is undefined for the
            system and should be reported as N/A).
        """
        best_arr, best_size = None, -1
        for value in vars(self).values():
            if isinstance(value, np.ndarray) and value.size > best_size:
                best_arr, best_size = value, value.size
        if best_arr is None or best_arr.size == 0:
            return False
        idx = int(rng.randint(best_arr.size))
        cur = best_arr.flat[idx]
        amax, amin = best_arr.max(), best_arr.min()
        if amax != cur:
            best_arr.flat[idx] = amax
        elif amin != cur:
            best_arr.flat[idx] = amin
        else:
            best_arr.flat[idx] = cur + 1
        return bool(best_arr.flat[idx] != cur)

