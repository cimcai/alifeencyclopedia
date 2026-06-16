# Where Else to Look for High-Order Entropy

Based on our findings that most systems show *near-zero* high-order entropy, here are promising directions to explore. Two important caveats frame this search:

- **The zeros are partly a measurement artifact.** Our compression-based Kolmogorov estimate cannot beat the i.i.d. entropy bound on short, high-entropy states, so `K(x)/n ≳ H_Shannon` and high-order entropy collapses to zero regardless of whether structure exists. Check the `reliable` flag (`EntropyMetrics.high_order_entropy_detailed`) and prefer larger inputs before treating a zero as meaningful.
- **We never reached replicator emergence.** High-order entropy is designed to become informative *after* self-replicators appear; our short runs (≤1000 steps) sit well before that regime. A zero here reflects the experimental setup more than the systems themselves.

Both caveats point to the same fix: longer runs, larger/reliable inputs, and explicitly searching for emergent replicators.

## 1. **Longer Computational Runs**

### Hypothesis
Self-replicators may emerge after many more steps than we've tested (500-5000 steps). The original BFF paper ran for much longer periods.

### Where to Look
- **Tierra/Avida**: Run for 10,000-100,000 steps to see if replicators evolve
- **BFF Systems**: Use primordial soup mode with longer runs (original paper used 2^17 programs)
- **Stringmol**: After many generations, catalytic cycles might emerge
- **Genetic Algorithms**: After convergence, evolved solutions might show structure

### Implementation
```python
# Test longer runs
for steps in [5000, 10000, 50000, 100000]:
    sim.run(steps=steps, collect_metrics=True)
    hoe = sim.get_high_order_entropy()
    if hoe > 0:
        print(f"Found HOE > 0 at step {steps}: {hoe}")
```

## 2. **Temporal Sequences (Time Series Analysis)**

### Hypothesis
High-order entropy might emerge in **sequences** of states over time, not just single snapshots. The relationships between states might reveal structure.

### Where to Look
- **Conway's Game of Life**: Glider patterns moving across space-time
- **Rule 110**: Complex patterns propagating over time
- **Boids**: Flocking patterns that persist over time
- **Lenia**: Continuous patterns that evolve

### Implementation
```python
# Collect state sequence
states = []
for _ in range(100):
    sim.step()
    states.append(sim.get_state())

# Flatten time series: [state0, state1, state2, ...]
time_series = np.concatenate([s.flatten() for s in states])
hoe = entropy_calculator.high_order_entropy(time_series)
```

## 3. **Evolved/Converged States**

### Hypothesis
After evolution converges, the final state might have more structure than random initial conditions.

### Where to Look
- **Genetic Algorithms**: After fitness convergence, genomes might show patterns
- **Tierra/Avida**: After many generations, evolved creatures might have structured code
- **BFF**: After symbiotic relationships form, programs might co-evolve structure

### Implementation
```python
# Run until convergence
sim.run(steps=1000)
# Check if converged (e.g., fitness stable)
if is_converged(sim):
    hoe = sim.get_high_order_entropy()
```

## 4. **Symbiotic/Interactive States**

### Hypothesis
When programs/systems interact meaningfully (symbiosis, communication), the **combined state** might show structure.

### Where to Look
- **BFF Symbiosis**: When programs form symbiotic pairs
- **Stringmol**: Catalytic cycles between strings
- **Tierra**: When creatures interact (parasitism, mutualism)
- **Boids**: When flocks form stable structures

### Implementation
```python
# For BFF: Analyze symbiotic pairs
for pair in symbiotic_pairs:
    combined_state = pair[0].code + pair[1].code
    hoe = entropy_calculator.high_order_entropy(combined_state)
```

## 5. **Emergent Patterns (Not Raw Grids)**

### Hypothesis
Raw grid states might be too low-level. **Extracted patterns** (gliders, loops, cycles) might show structure.

### Where to Look
- **Conway**: Extract glider patterns, oscillators, still lifes
- **Langton Loops**: Extract loop structures
- **Wireworld**: Extract logic gate patterns
- **Rule 110**: Extract propagating structures

### Implementation
```python
# Extract patterns from Conway
gliders = extract_gliders(grid)
if gliders:
    # Encode glider positions/types as sequence
    pattern_seq = encode_patterns(gliders)
    hoe = entropy_calculator.high_order_entropy(pattern_seq)
```

## 6. **Multi-Scale Analysis**

### Hypothesis
Structure might exist at different **levels of abstraction**, not just raw state.

### Where to Look
- **Hierarchical representations**: Clusters → clusters of clusters
- **Feature extraction**: Extract meaningful features, then analyze those
- **Graph representations**: Convert to graphs, analyze graph structure

### Implementation
```python
# Multi-scale: analyze at different resolutions
for scale in [1, 2, 4, 8]:
    downsampled = downsample(grid, scale)
    hoe = entropy_calculator.high_order_entropy(downsampled.flatten())
```

## 7. **Information Transfer/Communication**

### Hypothesis
Systems with **explicit information transfer** might develop structured communication protocols.

### Where to Look
- **BFF**: When programs exchange data
- **Tierra**: When creatures communicate via memory
- **Stringmol**: When strings catalyze reactions (information flow)
- **Wireworld**: Signal propagation patterns

### Implementation
```python
# Track information flow
communication_log = []
for step in range(1000):
    # Log what information is transferred
    transfers = sim.get_information_transfers()
    communication_log.extend(transfers)

hoe = entropy_calculator.high_order_entropy(np.array(communication_log))
```

## 8. **Different State Representations**

### Hypothesis
We might be measuring the **wrong representation**. Different encodings might reveal structure.

### Where to Look
- **Instruction sequences**: For VM-based systems, analyze instruction sequences
- **Behavioral traces**: What the system *does*, not what it *is*
- **Fitness landscapes**: How fitness changes over time
- **Interaction networks**: Who interacts with whom

### Implementation
```python
# For Tierra: analyze instruction sequences
for creature in sim.creatures:
    instructions = sim.memory[creature['start']:creature['end']]
    hoe = entropy_calculator.high_order_entropy(instructions)
```

## 9. **Primordial Soup Mode (BFF Original)**

### Hypothesis
The original BFF paper used a **primordial soup** where programs combine, execute, and split. This might be necessary for replicators to emerge.

### Where to Look
- **BFF with primordial_soup_mode=True**: Use the original interaction model
- **Larger populations**: 2^17 programs as in original paper
- **Random character injection**: Use uniform random bytes (0-255) as in paper

### Implementation
```python
config = {
    'primordial_soup_mode': True,
    'num_programs': 2**17,  # Large population
    'use_random_chars': True,  # Uniform random bytes
    'program_length': 64
}
sim = BFFSymbiosis(config=config)
sim.run(steps=100000)  # Long run
```

## 10. **Specific Initial Conditions**

### Hypothesis
Some **specific seeds** might lead to replicators faster than random initialization.

### Where to Look
- **Known replicators**: Initialize with known self-replicating patterns
- **Near-replicators**: Patterns that are almost self-replicating
- **Symbiotic pairs**: Initialize with complementary programs

### Implementation
```python
# Initialize with known replicator seed
replicator_code = known_replicator_pattern()
sim = BFFSymbiosis(config={
    'initial_code': [replicator_code] * 10,
    'num_programs': 10
})
```

## 11. **Compression-Based Analysis**

### Hypothesis
Maybe we need better **compression algorithms** or different compression approaches to detect structure.

> **Note:** The estimator already takes the *best* (tightest) bound across DEFLATE,
> bzip2, and LZMA, with calibrated overhead correction and a reliability floor
> (`MIN_RELIABLE_BYTES`). The main remaining lever here is not the compressor
> family but **input size and structure**: on short/high-entropy inputs no
> general-purpose compressor will beat the entropy bound, so `K(x)/n ≳ H` and
> high-order entropy floors at zero. Adding `zstd` or a context-mixing compressor
> is unlikely to change the zeros until inputs are larger and contain
> replicator-like structure.

### Where to Look
- **LZ77/LZ78**: Different compression algorithms
- **Context-based compression**: Use context-aware compressors
- **Domain-specific compression**: Compressors designed for the data type

### Implementation
```python
from analysis.metrics import EntropyMetrics

em = EntropyMetrics()
# 'best' already minimizes the overhead-corrected length across all compressors
detail = em.high_order_entropy_detailed(data)
if not detail['reliable']:
    print("Input too small for a trustworthy estimate:", detail['n_symbols'])
```

## 12. **Comparative Analysis Across Systems**

### Hypothesis
Maybe high-order entropy emerges when we **compare** systems or look at **differences** between states.

### Where to Look
- **State differences**: Analyze Δ(state_t, state_{t+1})
- **Cross-system comparison**: Compare Tierra vs Avida evolved code
- **Mutated vs non-mutated**: Already doing this, but could go deeper

## Recommended Priority Order

1. **Longer runs** (especially BFF primordial soup mode) - Most likely to find replicators
2. **Temporal sequences** - Easy to implement, might reveal patterns
3. **Evolved states** - After convergence, structure might emerge
4. **Different representations** - Instruction sequences, behavioral traces
5. **Emergent patterns** - Extract patterns, then analyze

## Next Steps

1. Create `analyze_long_runs.py` to test 10K-100K step runs
2. Create `analyze_temporal_sequences.py` to analyze time series
3. Create `analyze_evolved_states.py` to check post-convergence states
4. Modify BFF to use primordial soup mode by default for longer runs
5. Add pattern extraction utilities for Conway, Langton Loops, etc.

## References

- Original BFF paper: "Computational Life: How Well-formed, Self-replicating Programs Emerge from Simple Interaction" (arXiv:2406.19108)
- Our findings: Most systems show *near-zero* HOE in our setup. This is consistent with the paper's insight that HOE is primarily useful once replicators emerge, but is also partly a measurement artifact of compression-based KC on short, high-entropy, pre-replicator states (see the estimator notes in `metrics.md`).

