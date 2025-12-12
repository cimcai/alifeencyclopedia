# Noise and Randomness Injection in Core Primitives

## Overview

This document proposes adding configurable noise/randomness injection into core computational primitives across different simulations. This would make simulations more realistic (biological systems have noise) and potentially more interesting (stochastic behavior can lead to novel evolutionary paths).

## Rationale

### Benefits

1. **Biological Realism**: Real biological systems operate with noise at multiple levels:
   - Molecular noise (stochastic chemical reactions)
   - Thermal noise (Brownian motion)
   - Sensor noise (imperfect measurements)
   - Execution noise (protein folding errors, transcription errors)

2. **Evolutionary Robustness**: Noise can:
   - Prevent overfitting to deterministic behaviors
   - Encourage evolution of robust strategies
   - Create new evolutionary pathways
   - Increase diversity

3. **Emergent Behavior**: Small amounts of noise can:
   - Break symmetries
   - Create new interaction patterns
   - Lead to unexpected self-organization

### Potential Concerns

1. **Reproducibility**: Need seed control for experiments
2. **Performance**: Minimal overhead if done efficiently
3. **Tunability**: Should be configurable per simulation type

## Proposed Implementation Areas

### 1. Virtual Machine Simulations (Tierra, Avida, BFF)

**Current State**: Deterministic instruction execution (except JMP)

**Proposed Noise Injection**:

- **Instruction Execution Noise** (`execution_noise`):
  - Small probability (e.g., 0.001) of instruction mis-execution
  - Could execute wrong instruction, skip instruction, or execute NOP instead
  
- **Energy Calculation Noise** (`energy_noise`):
  - Add small random variation (±1-5%) to energy gains/losses
  - Represents metabolic variability
  
- **Memory Access Noise** (`memory_noise`):
  - Small probability of reading wrong memory location
  - Bit-flip errors during memory operations
  
- **Register Noise** (Avida):
  - Small random variation in register operations
  - Represents computational errors

**Example Configuration**:
```python
config = {
    'execution_noise': 0.001,  # 0.1% chance of mis-execution
    'energy_noise': 0.02,      # ±2% variation in energy calculations
    'memory_noise': 0.0001,    # 0.01% chance of memory error
}
```

### 2. Physics-Based Simulations (Boids, Xenobots)

**Current State**: Deterministic force calculations and movement

**Proposed Noise Injection**:

- **Thermal Noise** (`thermal_noise`):
  - Add small random forces to each agent
  - Represents Brownian motion / thermal fluctuations
  
- **Sensor Noise** (`sensor_noise`):
  - Add noise to neighbor detection distances
  - Add noise to velocity/position measurements
  
- **Actuation Noise** (Xenobots):
  - Add noise to muscle contraction forces
  - Add noise to temperature calculations
  
- **Collision Noise**:
  - Small random variations in collision responses

**Example Configuration**:
```python
config = {
    'thermal_noise': 0.01,     # Random force magnitude (as fraction of max_force)
    'sensor_noise': 0.05,       # ±5% noise in distance measurements
    'actuation_noise': 0.02,    # ±2% noise in muscle forces
}
```

### 3. Cellular Automata (Conway, Rule 30, etc.)

**Current State**: Deterministic rule application

**Proposed Noise Injection**:

- **Rule Application Noise** (`rule_noise`):
  - Small probability of applying wrong rule
  - Probabilistic rule transitions (e.g., 99% correct, 1% random)
  
- **State Transition Noise** (`transition_noise`):
  - Small probability of state flip during update
  - Represents environmental noise

**Example Configuration**:
```python
config = {
    'rule_noise': 0.001,        # 0.1% chance of wrong rule
    'transition_noise': 0.0001,  # 0.01% chance of random state flip
}
```

### 4. String-Based Systems (Stringmol)

**Current State**: Deterministic pattern matching and reactions

**Proposed Noise Injection**:

- **Pattern Matching Noise** (`matching_noise`):
  - Small probability of false positive/negative matches
  - Fuzzy matching with tolerance
  
- **Reaction Noise** (`reaction_noise`):
  - Variation in reaction probabilities
  - Stochastic product formation

**Example Configuration**:
```python
config = {
    'matching_noise': 0.01,     # 1% chance of matching error
    'reaction_noise': 0.05,      # ±5% variation in reaction rates
}
```

### 5. Genetic Algorithms

**Current State**: Deterministic fitness evaluation

**Proposed Noise Injection**:

- **Fitness Evaluation Noise** (`fitness_noise`):
  - Add small random variation to fitness scores
  - Represents environmental variability
  
- **Selection Noise** (`selection_noise`):
  - Small probability of selection error
  - Stochastic tournament outcomes

**Example Configuration**:
```python
config = {
    'fitness_noise': 0.02,      # ±2% noise in fitness scores
    'selection_noise': 0.01,    # 1% chance of selection error
}
```

## Implementation Strategy

### 1. Base Class Enhancement

Add noise configuration to `BaseSimulation`:

```python
class BaseSimulation(ABC):
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        # ... existing code ...
        
        # Noise configuration (default: no noise)
        self.noise_config = self.config.get('noise', {})
        self.enable_noise = self.config.get('enable_noise', False)
        
        # Random number generator for noise (seeded for reproducibility)
        noise_seed = self.config.get('noise_seed', None)
        self.noise_rng = np.random.RandomState(noise_seed)
```

### 2. Helper Methods

Add utility methods for common noise operations:

```python
def apply_noise(self, value: float, noise_level: float, noise_type: str = 'gaussian') -> float:
    """Apply noise to a value
    
    Args:
        value: Original value
        noise_level: Noise magnitude (as fraction or absolute)
        noise_type: 'gaussian', 'uniform', or 'none'
    
    Returns:
        Noisy value
    """
    if not self.enable_noise or noise_level == 0:
        return value
    
    if noise_type == 'gaussian':
        noise = self.noise_rng.normal(0, noise_level * abs(value))
    elif noise_type == 'uniform':
        noise = self.noise_rng.uniform(-noise_level * abs(value), noise_level * abs(value))
    else:
        return value
    
    return value + noise

def probabilistic_execution(self, probability: float, func, *args, **kwargs):
    """Execute function with given probability, otherwise return default"""
    if not self.enable_noise:
        return func(*args, **kwargs)
    
    if self.noise_rng.random() < probability:
        return func(*args, **kwargs)
    return None  # or appropriate default
```

### 3. Per-Simulation Integration

Each simulation would:
1. Check `self.enable_noise` before applying noise
2. Use `self.noise_config` to get noise levels
3. Use `self.apply_noise()` helper methods
4. Document noise parameters in docstrings

## Example: Tierra with Noise

```python
def _execute_instruction(self, creature: Dict, instruction: int):
    """Execute a single instruction with optional noise"""
    
    # Instruction execution noise
    if self.enable_noise:
        exec_noise = self.noise_config.get('execution_noise', 0.0)
        if self.noise_rng.random() < exec_noise:
            # Mis-execute: choose random instruction
            instruction = self.noise_rng.randint(0, 12)
    
    # ... execute instruction ...
    
    if instruction == self.ADD:
        base_energy = 10
        energy_noise = self.noise_config.get('energy_noise', 0.0)
        energy_gain = self.apply_noise(base_energy, energy_noise)
        creature['energy'] += energy_gain
```

## Configuration Examples

### Minimal Noise (Realistic)
```python
config = {
    'enable_noise': True,
    'noise_seed': 42,
    'noise': {
        'execution_noise': 0.0001,   # Very rare errors
        'energy_noise': 0.01,         # 1% metabolic variation
    }
}
```

### Moderate Noise (Interesting)
```python
config = {
    'enable_noise': True,
    'noise_seed': 42,
    'noise': {
        'execution_noise': 0.001,    # 0.1% errors
        'energy_noise': 0.05,        # 5% variation
        'thermal_noise': 0.02,       # Small thermal forces
    }
}
```

### High Noise (Chaotic)
```python
config = {
    'enable_noise': True,
    'noise_seed': 42,
    'noise': {
        'execution_noise': 0.01,     # 1% errors
        'energy_noise': 0.1,          # 10% variation
        'thermal_noise': 0.1,        # Significant thermal forces
    }
}
```

## Testing and Validation

1. **Reproducibility**: Same seed + same noise config = same results
2. **Default Behavior**: `enable_noise=False` preserves current deterministic behavior
3. **Gradual Rollout**: Start with one simulation (e.g., Tierra), validate, then expand
4. **Metrics Impact**: Track how noise affects entropy, computational cost, evolution

## Questions for Consideration

1. **Should noise be enabled by default?** 
   - Recommendation: No, keep deterministic as default, enable via config

2. **Should noise levels be simulation-specific or global?**
   - Recommendation: Simulation-specific, but with common parameter names where possible

3. **How to handle noise in visualization/snapshots?**
   - Recommendation: Visualize actual noisy state (more realistic)

4. **Should noise affect metrics collection?**
   - Recommendation: Yes, noise is part of the system being measured

5. **Performance impact?**
   - Recommendation: Minimal if checks are fast (`if self.enable_noise`)

## Next Steps

1. **Phase 1**: Implement base class noise infrastructure
2. **Phase 2**: Add noise to Tierra as proof of concept
3. **Phase 3**: Add noise to Avida and BFF
4. **Phase 4**: Add noise to physics simulations (Boids, Xenobots)
5. **Phase 5**: Add noise to remaining simulations
6. **Phase 6**: Document and create examples

## References

- Biological noise: "Stochasticity in gene expression" (Elowitz et al., 2002)
- Evolutionary robustness: "Robustness and evolvability" (Wagner, 2005)
- Digital evolution: Avida documentation on mutation and errors
