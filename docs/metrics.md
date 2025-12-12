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
- Information flow
- Entropy production rate

**Usage:**
```python
from analysis.metrics import EntropyMetrics

entropy = EntropyMetrics()
shannon_h = entropy.shannon_entropy(state)
mi = entropy.mutual_information(state1, state2)
```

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

