"""Entropy and information-theoretic measures"""

import numpy as np
from typing import Dict, Any, List, Optional, Union
from scipy.stats import entropy as scipy_entropy
from sklearn.metrics import mutual_info_score


class EntropyMetrics:
    """Entropy and information-theoretic metrics"""
    
    def shannon_entropy(self, data: np.ndarray, base: int = 2) -> float:
        """
        Calculate Shannon entropy
        
        Args:
            data: Input data (will be discretized if continuous)
            base: Logarithm base (2 for bits, e for nats)
        
        Returns:
            Shannon entropy
        """
        # Discretize if continuous
        if data.dtype == float or np.any(data != data.astype(int)):
            # Use histogram for continuous data
            hist, _ = np.histogram(data, bins=50)
            hist = hist[hist > 0]
            probs = hist / hist.sum()
        else:
            # Discrete data
            unique, counts = np.unique(data, return_counts=True)
            probs = counts / counts.sum()
        
        return scipy_entropy(probs, base=base)
    
    def joint_entropy(self, data1: np.ndarray, data2: np.ndarray, base: int = 2) -> float:
        """
        Calculate joint entropy H(X, Y)
        
        Args:
            data1: First variable
            data2: Second variable
            base: Logarithm base
        
        Returns:
            Joint entropy
        """
        # Create joint distribution
        if len(data1) != len(data2):
            raise ValueError("Data arrays must have same length")
        
        # Discretize
        bins = 20
        hist_2d, _, _ = np.histogram2d(data1, data2, bins=bins)
        hist_flat = hist_2d.flatten()
        hist_flat = hist_flat[hist_flat > 0]
        probs = hist_flat / hist_flat.sum()
        
        return scipy_entropy(probs, base=base)
    
    def mutual_information(self, data1: np.ndarray, data2: np.ndarray, base: int = 2) -> float:
        """
        Calculate mutual information I(X; Y)
        
        Args:
            data1: First variable
            data2: Second variable
            base: Logarithm base
        
        Returns:
            Mutual information
        """
        # Discretize for mutual information calculation
        bins = 20
        data1_disc = np.digitize(data1, np.linspace(data1.min(), data1.max(), bins))
        data2_disc = np.digitize(data2, np.linspace(data2.min(), data2.max(), bins))
        
        # Use sklearn's mutual_info_score
        mi = mutual_info_score(data1_disc, data2_disc)
        
        # Convert to desired base
        if base != 2:
            mi = mi / np.log2(base)
        
        return mi
    
    def conditional_entropy(self, data1: np.ndarray, data2: np.ndarray, base: int = 2) -> float:
        """
        Calculate conditional entropy H(X|Y)
        
        Args:
            data1: Variable X
            data2: Variable Y (condition)
            base: Logarithm base
        
        Returns:
            Conditional entropy
        """
        h_x = self.shannon_entropy(data1, base=base)
        mi_xy = self.mutual_information(data1, data2, base=base)
        
        return h_x - mi_xy
    
    def kolmogorov_complexity_approximation(self, data: np.ndarray) -> float:
        """
        Approximate Kolmogorov complexity using compression
        
        Args:
            data: Input data
        
        Returns:
            Approximate complexity (compressed size in bytes)
        """
        # Simple approximation: use gzip compression ratio
        import gzip
        
        data_bytes = data.tobytes()
        original_size = len(data_bytes)
        
        if original_size == 0:
            return 0.0
        
        compressed = gzip.compress(data_bytes)
        compressed_size = len(compressed)
        
        # For small arrays, compression overhead can dominate
        # Use minimum of compressed size and original size as approximation
        # This accounts for cases where data is not compressible or overhead dominates
        # Also, for very small arrays (< 20 bytes), use original size as lower bound
        if original_size < 20:
            # For very small data, compression overhead makes it unreliable
            # Use original size as approximation (data is likely incompressible)
            complexity = original_size
        else:
            complexity = min(compressed_size, original_size)
        
        return complexity
    
    def normalized_kolmogorov_complexity(self, data: np.ndarray) -> float:
        """
        Calculate normalized Kolmogorov complexity (KC / n)
        
        Args:
            data: Input data
        
        Returns:
            Normalized complexity (complexity divided by length)
        """
        n = data.size if isinstance(data, np.ndarray) else len(data)
        if n == 0:
            return 0.0
        
        kc = self.kolmogorov_complexity_approximation(data)
        return kc / n
    
    def high_order_entropy(self, data: np.ndarray, base: int = 2) -> float:
        """
        Calculate high-order entropy: H_shannon - KC_normalized
        
        High-order entropy captures information that can only be explained by
        relations between different characters/tokens, factoring out information
        that comes from sampling i.i.d. variables.
        
        Definition from: "Computational Life: How Well-formed, Self-replicating 
        Programs Emerge from Simple Interaction" (arXiv:2406.19108)
        
        Args:
            data: Input data (will be treated as sequence of tokens/bytes)
            base: Logarithm base (2 for bits)
        
        Returns:
            High-order entropy value
        """
        n = data.size if isinstance(data, np.ndarray) else len(data)
        if n == 0:
            return 0.0
        
        # Calculate Shannon entropy over individual tokens/bytes
        shannon_h = self.shannon_entropy(data, base=base)
        
        # Calculate Kolmogorov complexity approximation
        kc_bytes = self.kolmogorov_complexity_approximation(data)
        
        # Normalized KC in bits per symbol
        # KC is in bytes, convert to bits: kc_bytes * 8, then normalize by n
        normalized_kc_bits = (kc_bytes * 8) / n
        
        # High-order entropy = Shannon entropy - normalized Kolmogorov complexity (in bits)
        # This measures the information that can only be explained by relations between tokens
        high_order = shannon_h - normalized_kc_bits
        
        # High-order entropy can be negative if data is highly compressible (low KC)
        # or if compression overhead dominates. For meaningful interpretation,
        # we typically want positive values, but we'll return the raw value
        # (clamped to reasonable range to avoid extreme negatives from compression artifacts)
        return max(-8.0, high_order)  # Allow some negative values but clamp extreme ones
    
    def information_flow(self, time_series: List[np.ndarray], 
                        window_size: int = 10) -> np.ndarray:
        """
        Calculate information flow over time
        
        Args:
            time_series: List of states over time
            window_size: Window size for calculating flow
        
        Returns:
            Array of information flow values
        """
        if len(time_series) < window_size + 1:
            return np.array([])
        
        flows = []
        for i in range(len(time_series) - window_size):
            window = time_series[i:i+window_size+1]
            
            # Calculate entropy change
            entropy_start = self.shannon_entropy(window[0])
            entropy_end = self.shannon_entropy(window[-1])
            
            # Information flow = entropy change
            flow = entropy_end - entropy_start
            flows.append(flow)
        
        return np.array(flows)
    
    def thermodynamic_entropy_analog(self, state_space_volume: float) -> float:
        """
        Calculate thermodynamic entropy analog: S = k * log(Ω)
        
        Args:
            state_space_volume: Volume of accessible state space
        
        Returns:
            Entropy analog
        """
        # Boltzmann constant (in appropriate units)
        k = 1.0  # Normalized
        
        entropy = k * np.log(state_space_volume + 1e-10)
        return entropy
    
    def entropy_production_rate(self, entropy_series: np.ndarray, 
                               time_series: Optional[np.ndarray] = None) -> float:
        """
        Calculate entropy production rate
        
        Args:
            entropy_series: Entropy values over time
            time_series: Time values (if None, assumes unit steps)
        
        Returns:
            Average entropy production rate
        """
        if len(entropy_series) < 2:
            return 0.0
        
        if time_series is None:
            time_series = np.arange(len(entropy_series))
        
        # Calculate derivative (entropy change per time)
        entropy_diff = np.diff(entropy_series)
        time_diff = np.diff(time_series)
        
        # Avoid division by zero
        time_diff[time_diff == 0] = 1e-10
        
        rates = entropy_diff / time_diff
        
        # Average production rate (only positive changes)
        positive_rates = rates[rates > 0]
        if len(positive_rates) > 0:
            return np.mean(positive_rates)
        return 0.0
    
    def calculate_all_entropy_metrics(self, state: np.ndarray, 
                                     previous_state: Optional[np.ndarray] = None) -> Dict[str, float]:
        """
        Calculate all entropy metrics for a state
        
        Returns:
            Dictionary with all entropy metrics
        """
        metrics = {
            'shannon_entropy': self.shannon_entropy(state),
            'kolmogorov_complexity': self.kolmogorov_complexity_approximation(state)
        }
        
        if previous_state is not None:
            metrics['mutual_information'] = self.mutual_information(state, previous_state)
            metrics['joint_entropy'] = self.joint_entropy(state, previous_state)
            metrics['conditional_entropy'] = self.conditional_entropy(state, previous_state)
        
        return metrics

