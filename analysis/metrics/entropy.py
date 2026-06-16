"""Entropy and information-theoretic measures"""

import bz2
import gzip
import lzma
import zlib
import math
import numpy as np
from functools import lru_cache
from typing import Dict, Any, List, Optional, Union, Tuple
from scipy.stats import entropy as scipy_entropy
from sklearn.metrics import mutual_info_score


# Compressors used to approximate Kolmogorov complexity. Each entry maps a name
# to a callable that returns the compressed byte string. We take the *minimum*
# compressed length across compressors as the tightest available upper bound on
# K(x), since K is uncomputable and any compressor only ever over-estimates it.
#
# IMPORTANT: every general-purpose compressor emits a fixed header/footer
# (magic bytes, checksums, dictionary preamble). On short inputs this constant
# overhead dominates the output and makes genuinely compressible data look
# incompressible, which artificially drives high-order entropy toward zero.
# We therefore calibrate the per-compressor overhead on an empty input and
# subtract it (see ``_compressor_overhead``). ``zlib`` (raw DEFLATE) is included
# because it has the smallest header of the DEFLATE family.
_COMPRESSORS = {
    'zlib': lambda b: zlib.compress(b, 9),
    'gzip': lambda b: gzip.compress(b, 9),
    'bz2': lambda b: bz2.compress(b, 9),
    'lzma': lambda b: lzma.compress(b, preset=9),
}

# Below this many bytes the calibrated overhead correction is the same order of
# magnitude as the signal, so compression-based complexity (and therefore
# high-order entropy) should be treated as unreliable rather than reported as a
# hard zero.
MIN_RELIABLE_BYTES = 48


@lru_cache(maxsize=None)
def _compressor_overhead(name: str) -> int:
    """Fixed header/footer cost (in bytes) a compressor adds to any output.

    Calibrated by compressing an empty input. Subtracting this isolates the
    portion of the compressed size that actually encodes the data, which is the
    quantity that approximates Kolmogorov complexity.
    """
    return len(_COMPRESSORS[name](b''))


def to_symbol_stream(data: np.ndarray) -> np.ndarray:
    """Map an arbitrary state array onto a single, consistent byte/symbol stream.

    High-order entropy is ``H_Shannon(x) - K(x)/n``. For that subtraction to be
    meaningful, the Shannon term and the Kolmogorov (compression) term must be
    measured over the *same* alphabet and the *same* number of symbols ``n``.

    The previous implementation computed Shannon entropy per array element while
    approximating ``K`` from ``data.tobytes()``. For any non-``uint8`` dtype
    (e.g. a ``float64`` Lenia grid or an ``int64`` Avida tape) ``tobytes`` emits
    8 bytes per element, so the two terms used different ``n`` and different
    alphabets -- an apples-to-oranges subtraction that biases high-order entropy.

    This helper produces one canonical 1-D ``uint8`` stream:

    * already-``uint8`` data is used as-is (the BFF/byte-program case, matching
      the original paper's byte-level analysis);
    * other integer data with <= 256 distinct values is dense-rank coded so the
      symbol distribution (and hence Shannon entropy) is preserved exactly;
    * continuous or high-cardinality data is quantised into 256 bins.
    """
    flat = np.asarray(data).ravel()
    if flat.size == 0:
        return np.empty(0, dtype=np.uint8)

    if flat.dtype == np.uint8:
        return flat

    is_integer_like = np.issubdtype(flat.dtype, np.integer) or np.all(
        flat == np.floor(flat)
    )

    if is_integer_like:
        uniques = np.unique(flat)
        if uniques.size <= 256:
            # Dense-rank code: preserves the exact symbol distribution.
            codes = np.searchsorted(uniques, flat)
            return codes.astype(np.uint8)

    # Continuous or high-cardinality: quantise to 256 levels.
    fmin = float(np.min(flat))
    fmax = float(np.max(flat))
    if fmax == fmin:
        return np.zeros(flat.size, dtype=np.uint8)
    scaled = (flat.astype(np.float64) - fmin) / (fmax - fmin)
    return np.clip(np.round(scaled * 255.0), 0, 255).astype(np.uint8)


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
    
    def kolmogorov_complexity_approximation(self, data: np.ndarray,
                                            compressor: str = 'best') -> float:
        """
        Approximate Kolmogorov complexity using overhead-corrected compression.

        K(x) is uncomputable, so we use the compressed length as an upper bound.
        Two corrections are applied relative to a naive ``len(gzip.compress(x))``:

        1. **Overhead subtraction.** Every compressor adds a fixed header/footer.
           We subtract that calibrated constant (``_compressor_overhead``) so the
           returned value reflects only the bytes that encode the data. Without
           this, short-but-structured inputs look incompressible and high-order
           entropy is artificially floored near zero.
        2. **Best-of-many compressors.** We take the minimum corrected length
           across DEFLATE/bzip2/LZMA, since the tightest upper bound is the best
           available estimate of K(x).

        The result is clamped to ``[0, original_size]``: complexity can never be
        negative, nor exceed storing the raw data verbatim.

        Args:
            data: Input data
            compressor: 'best' (min across all) or a specific key in _COMPRESSORS

        Returns:
            Approximate complexity (overhead-corrected compressed size in bytes)
        """
        # Use the canonical symbol stream so complexity is measured on the same
        # alphabet/length as Shannon entropy (see ``to_symbol_stream``).
        data_bytes = to_symbol_stream(data).tobytes()
        original_size = len(data_bytes)

        if original_size == 0:
            return 0.0

        if compressor == 'best':
            names = list(_COMPRESSORS.keys())
        elif compressor in _COMPRESSORS:
            names = [compressor]
        else:
            raise ValueError(f"Unknown compressor '{compressor}'. "
                             f"Choose 'best' or one of {list(_COMPRESSORS)}.")

        corrected_sizes = []
        for name in names:
            compressed_size = len(_COMPRESSORS[name](data_bytes))
            corrected = compressed_size - _compressor_overhead(name)
            corrected_sizes.append(corrected)

        complexity = min(corrected_sizes)

        # Bound to the physically meaningful range: 0 <= K_hat <= original_size.
        return float(min(max(complexity, 0.0), original_size))

    def normalized_kolmogorov_complexity(self, data: np.ndarray) -> float:
        """
        Calculate normalized Kolmogorov complexity (KC / n)
        
        Args:
            data: Input data
        
        Returns:
            Normalized complexity (complexity divided by length)
        """
        stream = to_symbol_stream(data)
        n = stream.size
        if n == 0:
            return 0.0
        
        kc = self.kolmogorov_complexity_approximation(stream)
        return kc / n

    def high_order_entropy_detailed(self, data: np.ndarray,
                                    base: int = 2) -> Dict[str, Any]:
        """Compute high-order entropy together with its components and a
        reliability flag.

        High-order entropy is ``H_Shannon(x) - K(x)/n`` and captures information
        that can only be explained by relations between tokens, factoring out
        the part attributable to i.i.d. sampling. (Definition from "Computational
        Life: How Well-formed, Self-replicating Programs Emerge from Simple
        Interaction", arXiv:2406.19108.)

        Crucial caveat surfaced by this method: ``K`` is approximated by
        compression, and on short inputs the compressor cannot even reach the
        i.i.d. entropy bound, so ``K/n`` can meet or exceed ``H_Shannon`` and the
        difference collapses to ~0 *regardless of whether real structure exists*.
        A hard zero is therefore ambiguous -- it can mean "no high-order
        structure" or "input too short to tell". We expose ``reliable`` so callers
        can distinguish the two instead of reporting a misleading zero.

        Returns a dict with keys: ``high_order_entropy``, ``shannon_entropy``,
        ``normalized_kc_bits``, ``n_symbols``, ``reliable``.
        """
        stream = to_symbol_stream(data)
        n = int(stream.size)

        if n == 0:
            return {
                'high_order_entropy': float('nan'),
                'shannon_entropy': 0.0,
                'normalized_kc_bits': 0.0,
                'n_symbols': 0,
                'reliable': False,
            }

        # Shannon entropy and KC are both computed on the SAME canonical stream,
        # so they share an alphabet and length ``n`` -- the subtraction below is
        # now dimensionally consistent (both in bits per symbol).
        shannon_h = self.shannon_entropy(stream, base=base)
        kc_bytes = self.kolmogorov_complexity_approximation(stream)

        bits_per_byte = 8.0 if base == 2 else 8.0 / math.log2(base)
        normalized_kc_bits = (kc_bytes * bits_per_byte) / n

        high_order = shannon_h - normalized_kc_bits
        reliable = n >= MIN_RELIABLE_BYTES

        return {
            'high_order_entropy': float(high_order),
            'shannon_entropy': float(shannon_h),
            'normalized_kc_bits': float(normalized_kc_bits),
            'n_symbols': n,
            'reliable': bool(reliable),
        }

    def high_order_entropy(self, data: np.ndarray, base: int = 2,
                           require_reliable: bool = False) -> float:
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
            require_reliable: if True, inputs shorter than ``MIN_RELIABLE_BYTES``
                return NaN rather than a compression-artifact value. This avoids
                reporting a spurious near-zero for inputs too small for the
                compression-based estimate to be trustworthy.

        Returns:
            High-order entropy value (NaN if unreliable and ``require_reliable``)
        """
        detail = self.high_order_entropy_detailed(data, base=base)

        if require_reliable and not detail['reliable']:
            return float('nan')

        # Guard against pathological compression artifacts (e.g. a tiny input
        # whose header dominates) without silently flooring genuine structure to
        # zero: clamp only the extreme negative tail.
        return max(-8.0, detail['high_order_entropy'])
    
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

