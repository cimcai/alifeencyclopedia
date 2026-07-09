"""Cross-system measures of emergent complexity.

This module operationalizes a small, deliberately heterogeneous battery of
complexity measures that can be evaluated on *any* simulation exposing the
``BaseSimulation`` interface (``get_state``/``step``). The point of the battery
is not that every number is comparable across every system -- it manifestly is
not -- but to make explicit *which* measures are representation-sensitive and
which are dynamics-based, so a reader can tell a genuine structural signal from
a serialization artifact.

Five families are implemented:

1. Information / statistical -- high-order entropy density (bits/symbol),
   reported with a reliability flag (representation-sensitive).
2. Algorithmic / construction -- normalized LZ78 assembly index, a phrase-count
   proxy for assembly-theory-style construction cost (representation-sensitive).
3. Dynamics -- damage-spreading fraction (Derrida-style perturbation
   divergence). Dynamics-based; only defined for systems that are reproducible
   from a fixed seed, otherwise reported as N/A.
4. Resource / thermodynamic -- update activity (fraction of state changed per
   step) and the implied Landauer erasure floor in joules/step at 300 K.
   Dynamics-based.
5. Evolutionary / diversity -- effective k-gram diversity (Hill number of order
   1 over length-k blocks), a representation-sensitive proxy for population
   diversity.

Every measure is wrapped so that a failure on an exotic state representation is
recorded as ``None`` (rendered "N/A" downstream) rather than crashing the
battery -- absence of a number is itself an honest result.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from analysis.metrics.entropy import EntropyMetrics, to_symbol_stream, MIN_RELIABLE_BYTES

# Boltzmann constant (J/K) and a conventional room temperature (K). The Landauer
# bound says erasing one bit dissipates at least kT ln 2 joules.
_BOLTZMANN = 1.380649e-23
_TEMPERATURE_K = 300.0
LANDAUER_J_PER_BIT = _BOLTZMANN * _TEMPERATURE_K * math.log(2.0)

_ENTROPY = EntropyMetrics()


# --------------------------------------------------------------------------- #
# Family 1: information / statistical
# --------------------------------------------------------------------------- #
def high_order_entropy_density(state_array: np.ndarray) -> Dict[str, Any]:
    """High-order entropy (bits/symbol) with a reliability flag.

    Thin wrapper over :meth:`EntropyMetrics.high_order_entropy_detailed` that
    keeps the reliability bookkeeping attached to the number.
    """
    detail = _ENTROPY.high_order_entropy_detailed(state_array)
    return {
        "hoe_bits_per_symbol": float(detail["high_order_entropy"]),
        "shannon_bits_per_symbol": float(detail["shannon_entropy"]),
        "n_symbols": int(detail["n_symbols"]),
        "reliable": bool(detail["reliable"]),
    }


# --------------------------------------------------------------------------- #
# Family 2: algorithmic / construction (assembly index proxy)
# --------------------------------------------------------------------------- #
def lz78_phrase_count(stream: bytes) -> int:
    """Number of LZ78 phrases (distinct dictionary entries) in ``stream``.

    The LZ78 phrase count is a standard, computable proxy for the number of
    distinct construction steps with reuse -- the same intuition assembly theory
    formalizes as the assembly index. Highly repetitive / modular sequences have
    few phrases; incompressible sequences have ~n/log n phrases.
    """
    seen: set = set()
    phrases = 0
    w = b""
    for byte in stream:
        wc = w + bytes([byte])
        if wc in seen:
            w = wc
        else:
            seen.add(wc)
            phrases += 1
            w = b""
    if w:
        phrases += 1
    return phrases


def assembly_index_density(state_array: np.ndarray) -> Dict[str, Any]:
    """Normalized LZ78 assembly-index proxy.

    Returns the raw phrase count and the density (phrases / n_symbols). The
    density is in [0, ~1/log n]; higher means more distinct building blocks per
    symbol (less modular reuse).
    """
    stream = to_symbol_stream(state_array).tobytes()
    n = len(stream)
    if n == 0:
        return {"assembly_phrases": 0, "assembly_density": float("nan"), "n_symbols": 0}
    phrases = lz78_phrase_count(stream)
    return {
        "assembly_phrases": int(phrases),
        "assembly_density": float(phrases / n),
        "n_symbols": int(n),
    }


# --------------------------------------------------------------------------- #
# Family 5: evolutionary / diversity (effective k-gram diversity)
# --------------------------------------------------------------------------- #
def effective_kgram_diversity(state_array: np.ndarray, k: int = 4) -> Dict[str, Any]:
    """Effective number of distinct length-``k`` blocks (Hill number, q=1).

    Computed as ``exp(H)`` where ``H`` is the Shannon entropy (in nats) of the
    distribution of length-``k`` windows over the canonical symbol stream. For
    population/sequence systems this tracks genotype diversity; for grids it
    tracks spatial-pattern diversity. The interpretation therefore differs by
    system class -- this is a representation-sensitive proxy, reported as such.
    """
    stream = to_symbol_stream(state_array)
    n = stream.size
    if n < k:
        return {"effective_kgram_diversity": float("nan"), "distinct_kgrams": 0, "k": k}
    # Build k-grams as tuples for hashing.
    windows = np.lib.stride_tricks.sliding_window_view(stream, k)
    # Hash each window to a single integer for fast counting.
    weights = (256 ** np.arange(k, dtype=object))
    keys = (windows.astype(object) * weights).sum(axis=1)
    _, counts = np.unique(keys.astype(str), return_counts=True)
    probs = counts / counts.sum()
    h_nats = -np.sum(probs * np.log(probs))
    return {
        "effective_kgram_diversity": float(math.exp(h_nats)),
        "distinct_kgrams": int(len(counts)),
        "k": k,
    }


# --------------------------------------------------------------------------- #
# Families 3 & 4: dynamics-based measures (require running the simulation)
# --------------------------------------------------------------------------- #
def _seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)


def _build(sim_class, config: Dict[str, Any], seed: int):
    """Construct a simulation with global RNGs seeded for reproducibility."""
    _seed_everything(seed)
    return sim_class(config=dict(config))


def _largest_array_attr(sim) -> Tuple[Optional[str], Optional[np.ndarray]]:
    """Find the simulation's dominant ndarray attribute (its 'state grid')."""
    best_name, best_arr, best_size = None, None, -1
    for name, value in vars(sim).items():
        if isinstance(value, np.ndarray) and value.size > best_size:
            best_name, best_arr, best_size = name, value, value.size
    return best_name, best_arr


def _canonical(sim) -> np.ndarray:
    """Canonical symbol stream of a simulation's current state."""
    try:
        arr = sim._state_to_array(sim.get_state())
    except Exception:
        return np.empty(0, dtype=np.uint8)
    return to_symbol_stream(arr)


def _perturb_in_place(arr: np.ndarray, rng: np.random.RandomState) -> bool:
    """Flip a single cell of ``arr`` to a guaranteed-different value."""
    if arr.size == 0:
        return False
    idx = rng.randint(arr.size)
    cur = arr.flat[idx]
    amax, amin = arr.max(), arr.min()
    if amax != cur:
        arr.flat[idx] = amax
    elif amin != cur:
        arr.flat[idx] = amin
    else:
        # Constant array: nudge by one unit (works for int and float dtypes).
        arr.flat[idx] = cur + 1
    return arr.flat[idx] != cur


def _normalized_divergence(a: np.ndarray, b: np.ndarray) -> float:
    """Fraction of differing symbols between two canonical streams.

    Positionwise (Hamming) distance over the shared prefix. This is the default
    damage metric; it assumes the two streams are positionally aligned.
    """
    n = min(a.size, b.size)
    if n == 0:
        return float("nan")
    return float(np.mean(a[:n] != b[:n]))


def _jsd_divergence(a: np.ndarray, b: np.ndarray) -> float:
    """Jensen--Shannon divergence (bits, base 2) between symbol distributions.

    An *alignment-free* alternative to Hamming distance: it compares the two
    states' symbol histograms rather than their positionwise values, so it does
    not assume the streams are the same length or positionally registered. This
    is the natural robustness control for variable-size populations (Stringmol,
    BFF, Tierra, Avida), where positionwise alignment is itself a choice. The
    base-2 JSD is bounded in [0, 1].
    """
    if a.size == 0 or b.size == 0:
        return float("nan")
    alphabet = np.union1d(np.unique(a), np.unique(b))
    pa = np.array([np.count_nonzero(a == s) for s in alphabet], dtype=float)
    pb = np.array([np.count_nonzero(b == s) for s in alphabet], dtype=float)
    pa /= pa.sum()
    pb /= pb.sum()
    m = 0.5 * (pa + pb)

    def _kl(p: np.ndarray, q: np.ndarray) -> float:
        mask = p > 0
        return float(np.sum(p[mask] * np.log2(p[mask] / q[mask])))

    return 0.5 * _kl(pa, m) + 0.5 * _kl(pb, m)


_DIVERGENCE_METRICS = {
    "hamming": _normalized_divergence,
    "jsd": _jsd_divergence,
}


def damage_spreading(
    sim_class,
    config: Dict[str, Any],
    burn_in: int = 5,
    horizon: int = 30,
    replicates: int = 3,
    base_seed: int = 12345,
) -> Dict[str, Any]:
    """Derrida-style damage-spreading fraction.

    Protocol per replicate:
      1. Build reference sim, run ``burn_in`` steps, snapshot canonical state.
      2. Build a twin from the same seed; verify it is bit-identical after the
         same burn-in (reproducibility gate). If not, the system is not
         reproducible from a fixed seed and damage spreading is undefined (N/A).
      3. Apply a minimal single-site perturbation to the twin (``sim.perturb``).
      4. Run both reference and twin for ``horizon`` steps under *common random
         numbers* (both reseeded to the same value before the horizon) so that
         for stochastic systems the only difference between the trajectories is
         the perturbation itself, then measure the fraction of canonical symbols
         that differ.

    Returns the mean divergence across replicates (or ``None`` with a reason).
    """
    divergences: List[float] = []
    for r in range(replicates):
        seed = base_seed + r
        try:
            ref = _build(sim_class, config, seed)
            ref.run(steps=burn_in, collect_metrics=False)
            ref_after_burn = _canonical(ref).copy()

            twin = _build(sim_class, config, seed)
            twin.run(steps=burn_in, collect_metrics=False)
            twin_after_burn = _canonical(twin).copy()
        except Exception as exc:  # noqa: BLE001
            return {"damage_spreading": None, "reason": f"build/burn-in failed: {exc}"}

        # Reproducibility gate.
        if ref_after_burn.size == 0 or twin_after_burn.size == 0:
            return {"damage_spreading": None, "reason": "empty canonical state"}
        if _normalized_divergence(ref_after_burn, twin_after_burn) > 0.0:
            return {
                "damage_spreading": None,
                "reason": "not reproducible from seed (stochastic, unseeded)",
            }

        rng = np.random.RandomState(seed)
        try:
            perturbed = bool(twin.perturb(rng))
        except Exception as exc:  # noqa: BLE001
            return {"damage_spreading": None, "reason": f"perturb() failed: {exc}"}
        if not perturbed:
            return {"damage_spreading": None, "reason": "no perturbable state"}

        # Common random numbers: replay the identical stochastic stream for both
        # trajectories so divergence is attributable to the perturbation, not to
        # different RNG draws. (Deterministic systems are unaffected.)
        horizon_seed = seed + 100_000
        try:
            _seed_everything(horizon_seed)
            ref.run(steps=horizon, collect_metrics=False)
            _seed_everything(horizon_seed)
            twin.run(steps=horizon, collect_metrics=False)
        except Exception as exc:  # noqa: BLE001
            return {"damage_spreading": None, "reason": f"horizon run failed: {exc}"}

        divergences.append(_normalized_divergence(_canonical(ref), _canonical(twin)))

    finite = [d for d in divergences if d == d]  # drop NaN
    if not finite:
        return {"damage_spreading": None, "reason": "no finite divergence samples"}
    return {
        "damage_spreading": float(np.mean(finite)),
        "damage_spreading_std": float(np.std(finite)),
        "replicates": len(finite),
    }


def activity_and_landauer(
    sim_class,
    config: Dict[str, Any],
    burn_in: int = 5,
    horizon: int = 30,
    base_seed: int = 12345,
) -> Dict[str, Any]:
    """Update activity and the implied Landauer erasure floor.

    Activity ``alpha`` is the mean fraction of canonical state symbols that
    change from one step to the next over ``horizon`` steps. The Landauer floor
    treats each changed symbol as erasing its prior content: assuming
    ``log2(alphabet)`` bits per symbol, the minimum dissipation is
    ``changed_symbols * bits_per_symbol * kT ln2`` joules per step. This is a
    lower bound under the (charitable) assumption that every overwrite is
    logically irreversible.
    """
    try:
        sim = _build(sim_class, config, base_seed)
        sim.run(steps=burn_in, collect_metrics=False)
    except Exception as exc:  # noqa: BLE001
        return {"activity": None, "landauer_j_per_step": None, "reason": f"build failed: {exc}"}

    prev = _canonical(sim)
    if prev.size == 0:
        return {"activity": None, "landauer_j_per_step": None, "reason": "empty state"}

    alphabet = int(np.unique(prev).size)
    bits_per_symbol = max(1.0, math.log2(alphabet)) if alphabet > 1 else 1.0

    changed_fractions: List[float] = []
    changed_counts: List[float] = []
    for _ in range(horizon):
        try:
            sim.run(steps=1, collect_metrics=False)
        except Exception:
            break
        cur = _canonical(sim)
        n = min(prev.size, cur.size)
        if n == 0:
            break
        diff = prev[:n] != cur[:n]
        changed_fractions.append(float(np.mean(diff)))
        changed_counts.append(float(np.sum(diff)))
        prev = cur

    if not changed_fractions:
        return {"activity": None, "landauer_j_per_step": None, "reason": "no steps measured"}

    alpha = float(np.mean(changed_fractions))
    mean_changed = float(np.mean(changed_counts))
    landauer = mean_changed * bits_per_symbol * LANDAUER_J_PER_BIT
    return {
        "activity": alpha,
        "landauer_j_per_step": float(landauer),
        "bits_per_symbol": float(bits_per_symbol),
        "mean_changed_symbols_per_step": mean_changed,
    }


# --------------------------------------------------------------------------- #
# Battery driver
# --------------------------------------------------------------------------- #
@dataclass
class SystemMeasures:
    system: str
    # Family 1
    hoe_bits_per_symbol: Optional[float] = None
    hoe_reliable: Optional[bool] = None
    shannon_bits_per_symbol: Optional[float] = None
    n_symbols: Optional[int] = None
    # Family 2
    assembly_density: Optional[float] = None
    assembly_phrases: Optional[int] = None
    # Family 3
    damage_spreading: Optional[float] = None
    damage_spreading_std: Optional[float] = None
    damage_spreading_note: Optional[str] = None
    # Family 4
    activity: Optional[float] = None
    landauer_j_per_step: Optional[float] = None
    # Family 5
    effective_kgram_diversity: Optional[float] = None

    def as_row(self) -> Dict[str, Any]:
        return asdict(self)


def measure_system(
    system: str,
    sim_class,
    config: Dict[str, Any],
    snapshot_steps: int = 50,
    base_seed: int = 12345,
    burn_in: int = 5,
    horizon: int = 30,
    replicates: int = 3,
) -> SystemMeasures:
    """Compute the full five-family battery for one system.

    Static measures (families 1, 2, 5) are evaluated on the state after
    ``snapshot_steps`` steps; dynamic measures (families 3, 4) run their own
    burn-in/horizon protocol.
    """
    result = SystemMeasures(system=system)

    # --- Static snapshot for families 1, 2, 5 ---
    try:
        sim = _build(sim_class, config, base_seed)
        sim.run(steps=snapshot_steps, collect_metrics=False)
        state_array = sim._state_to_array(sim.get_state())

        f1 = high_order_entropy_density(state_array)
        result.hoe_bits_per_symbol = f1["hoe_bits_per_symbol"]
        result.hoe_reliable = f1["reliable"]
        result.shannon_bits_per_symbol = f1["shannon_bits_per_symbol"]
        result.n_symbols = f1["n_symbols"]

        f2 = assembly_index_density(state_array)
        result.assembly_density = f2["assembly_density"]
        result.assembly_phrases = f2["assembly_phrases"]

        f5 = effective_kgram_diversity(state_array)
        result.effective_kgram_diversity = f5["effective_kgram_diversity"]
    except Exception as exc:  # noqa: BLE001
        result.damage_spreading_note = f"static measures failed: {exc}"

    # --- Family 3: damage spreading ---
    f3 = damage_spreading(
        sim_class, config, burn_in=burn_in, horizon=horizon,
        replicates=replicates, base_seed=base_seed,
    )
    result.damage_spreading = f3.get("damage_spreading")
    result.damage_spreading_std = f3.get("damage_spreading_std")
    if result.damage_spreading is None:
        result.damage_spreading_note = f3.get("reason")

    # --- Family 4: activity + Landauer ---
    f4 = activity_and_landauer(
        sim_class, config, burn_in=burn_in, horizon=horizon, base_seed=base_seed,
    )
    result.activity = f4.get("activity")
    result.landauer_j_per_step = f4.get("landauer_j_per_step")

    return result
