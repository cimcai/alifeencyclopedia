# Metrics Documentation

## Computational Metrics

Tracks computational load including:
- CPU time (process time and wall time)
- Memory usage
- Algorithmic complexity estimation

**Usage:**
```python
from analysis.metrics import ComputationalMetrics

metrics = ComputationalMetrics()
result = metrics.measure_step_time(simulation.step)
print(result)  # {'cpu_time': ..., 'wall_time': ..., 'memory_delta': ...}
```

## Energy Metrics

Estimates energy consumption based on:
- CPU cycles and utilization
- Memory accesses
- Instruction counts

**Usage:**
```python
from analysis.metrics import EnergyMetrics

energy = EnergyMetrics(cpu_freq_ghz=3.0)
energy_estimate = energy.estimate_total_energy(
    cpu_time=1.0,
    memory_accesses=1000,
    instructions=10000
)
```

## Entropy Metrics

Information-theoretic measures:
- Shannon entropy
- Mutual information
- Joint and conditional entropy
- Kolmogorov complexity approximation
- High-order entropy (Shannon entropy − normalized Kolmogorov complexity)
- Information flow
- Entropy production rate

**Usage:**
```python
from analysis.metrics import EntropyMetrics

entropy = EntropyMetrics()
shannon_h = entropy.shannon_entropy(state)
mi = entropy.mutual_information(state1, state2)

# High-order entropy with full diagnostics
detail = entropy.high_order_entropy_detailed(state)
# {'high_order_entropy': ..., 'shannon_entropy': ..., 'normalized_kc_bits': ...,
#  'n_symbols': ..., 'reliable': True/False}
```

### High-order entropy: estimator notes and the "zero" caveat

High-order entropy is `H_Shannon(x) − K(x)/n`. Since `K(x)` is uncomputable, it
is approximated by compressed length. Our estimator deliberately avoids the
"crude single-`gzip`" approach, which floors values near zero on small inputs:

1. **Consistent symbol alphabet.** The state is mapped to one canonical
   byte/symbol stream (`to_symbol_stream`) so that the Shannon term and the
   compression term share the same alphabet and the same length `n`. This fixes
   an apples-to-oranges bug where non-`uint8` states (float grids, wide-integer
   tapes) inflated the byte count 8× relative to the symbol count.
2. **Overhead correction.** Each compressor's fixed header/footer cost is
   calibrated on an empty input and subtracted.
3. **Best-of-many-compressors.** The tightest (minimum) corrected length across
   DEFLATE, bzip2, and LZMA is used as the upper bound on `K(x)`.
4. **Reliability floor.** Inputs shorter than `MIN_RELIABLE_BYTES` (48) are
   flagged `reliable=False`. Use `high_order_entropy(data, require_reliable=True)`
   to get `NaN` instead of a misleading near-zero.

**Interpretation caveat:** a high-order entropy of ~0 is *ambiguous*. It can mean
"no high-order structure" **or** "the compression-based estimate cannot reach the
i.i.d. entropy bound for this (short/high-entropy) input." For high-entropy
states `K(x)/n ≳ H_Shannon`, so the difference collapses to zero regardless of
real structure. Always check the `reliable` flag and prefer longer/larger inputs
before reading zeros as a genuine absence of complexity.

## Metrics Collection

All simulations automatically collect metrics when `collect_metrics=True`:

```python
sim.run(steps=100, collect_metrics=True)
summary = sim.get_metrics_summary()
```

The summary includes:
- Total CPU time
- Average step time
- Maximum memory usage
- Total energy consumption
- Average and final entropy

