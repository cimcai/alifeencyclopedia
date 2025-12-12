# Xenobots References and Implementation Notes

## Original Source

**Kriegman, S., Blackiston, D., Levin, M., & Bongard, J.** (2020). A scalable pipeline for designing reconfigurable organisms. *Proceedings of the National Academy of Sciences*, 117(4), 1853-1859.  
DOI: [10.1073/pnas.1910837117](https://doi.org/10.1073/pnas.1910837117)

## What's From the Paper

The original Xenobots research involved:
- **Real biological cells**: Xenopus laevis (African clawed frog) embryonic cells
- **Evolutionary design**: Using an evolutionary algorithm to design cell configurations
- **Self-assembly**: Cells self-organize into functional structures
- **Cilia-based locomotion**: Some cells have cilia that beat to create movement
- **Collective behavior**: Multiple xenobots can work together

## Implementation Notes

**UPDATE**: We now use a **3D voxel-based implementation** that is much closer to the actual reconfigurable_organisms system. This implementation includes:

- **3D voxel grid representation** (like the actual system)
- **Simplified CPPN** for generating structures
- **Temperature-based muscle actuation** (not cilia-based)
- **Proper validation** (voxel density, muscle requirement)

However, it still uses **simplified physics** (not VoxCad engine) and is a Python-only implementation. The following notes describe what's implemented vs what's simplified:

### How the Actual System Works

Based on the reconfigurable_organisms repository code:

1. **CPPN-based Generation**: Uses Compositional Pattern Producing Networks (CPPNs) to generate organism structures
   - Source: https://github.com/skriegman/reconfigurable_organisms/blob/master/exp/Locomotion_pass1.py
   - CPPNs generate phase offsets and material types (muscle vs passive tissue)
   - Genotype/Phenotype system separates encoding from physical structure

2. **Voxel-based Representation**: Uses 3D voxel grids (e.g., 8×8×7) rather than individual cells
   - Each voxel can be: empty, passive material, or muscle
   - Uses VoxCad physics engine for simulation

3. **Temperature-based Actuation**: Muscles contract based on temperature oscillations
   - `temp_amp`: Temperature amplitude (e.g., 39.47°C for 50% volumetric change)
   - `frequency`: Oscillation frequency (e.g., 5 Hz)
   - `phase_offset`: CPPN-generated phase offsets control contraction timing

4. **Evolutionary Optimization**: Uses Pareto optimization with objectives:
   - Fitness: displacement/distance traveled
   - Age: generation number
   - Constraints: minimum percent full, at least one muscle voxel required

5. **Validation**: Phenotype validation checks:
   - No NaN values
   - Minimum percent full (e.g., 25% of voxels must be material)
   - At least one muscle voxel required for movement

### Mutation Logic

The mutation system is adapted from the official reconfigurable_organisms repository:
- **Source**: https://github.com/skriegman/reconfigurable_organisms/blob/master/tools/mutation.py
- **Approach**: Similar to `create_new_children_through_mutation()` - attempts mutations until valid, with max attempts limit
- **Mutation Types**: 
  - Cell position mutations (small displacements)
  - Cell type mutations (toggle cilia status)
  - Cilia phase mutations (adjust beating phase)
  - Add/remove cells (structural changes)
- **Validation**: Uses `_is_valid_xenobot()` similar to `phenotype.is_valid()` checks in the original code

**Note**: The original mutation.py works with CPPNs (Compositional Pattern Producing Networks) and genotypes/phenotypes, which is much more sophisticated than our simplified cell-based model. Our implementation adapts the mutation principles (probability-based selection, validation, retry logic) to work with our simpler framework.

### Simplified/Invented Elements

Our implementation differs significantly from the actual system:

1. **Representation**: We use 2D cells with positions/velocities, not 3D voxel grids
2. **Physics Model**: Uses simplified force-based physics (adhesion, contraction, cilia forces) rather than VoxCad physics engine
3. **Actuation**: Uses simplified cilia-based propulsion, not temperature-driven muscle contraction
4. **Generation**: Random initialization, not CPPN-based generation
5. **Cell Behavior**: Simplified cell-cell interactions and forces, not based on actual biological cell mechanics
6. **Cilia Model**: Simplified periodic force model, not actual cilia beating mechanics
7. **Evolution**: Includes mutation system inspired by the repository, but simplified (no CPPNs, no Pareto optimization, no evolutionary algorithm)
8. **Self-Assembly**: Simplified initial configuration, not the complex self-assembly process
9. **Objectives**: No fitness-based evolution, just physics simulation

### Key Differences Summary

| Feature | Actual System | Our Implementation |
|---------|---------------|-------------------|
| Representation | 3D voxel grid | 2D cells |
| Generation | CPPN networks | Random initialization |
| Physics | VoxCad engine | Simplified forces |
| Actuation | Temperature-based muscle contraction | Cilia-based propulsion |
| Evolution | Pareto optimization | Mutation only (no selection) |
| Validation | Voxel density + muscle check | Cell count + compactness |

### What This Simulation Represents

This is a **conceptual simulation** inspired by Xenobots that:
- Shows how collections of cells might move and interact
- Demonstrates basic principles of collective behavior
- Uses simplified physics to approximate cell adhesion and movement
- Models cilia-based propulsion in a simplified way

### Limitations

- **Not biologically accurate**: Does not model actual cell biology, membrane mechanics, or biological processes
- **Simplified physics**: Uses basic force calculations, not detailed biophysics
- **No evolution**: Does not include the evolutionary design process from the paper
- **No self-repair**: Does not model cell division, death, or repair mechanisms

## Repository References

The actual implementation code is available at:
- **Repository**: https://github.com/skriegman/reconfigurable_organisms
- **Mutation logic**: https://github.com/skriegman/reconfigurable_organisms/blob/master/tools/mutation.py
- **Example experiment**: https://github.com/skriegman/reconfigurable_organisms/blob/master/exp/Locomotion_pass1.py

## For Accurate Xenobots Research

To study actual Xenobots, refer to:
- The original PNAS paper (citation above)
- The reconfigurable_organisms GitHub repository (see above)
- Follow-up research by the same authors
- Biological cell mechanics literature
- Computational biology models of cell behavior
