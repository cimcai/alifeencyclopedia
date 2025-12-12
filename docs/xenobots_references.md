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

**IMPORTANT**: This implementation is a **simplified simulation** and does NOT directly replicate the biological mechanisms from the paper. The following are **simplified approximations**:

### Simplified/Invented Elements

1. **Physics Model**: Uses simplified force-based physics (adhesion, contraction, cilia forces) rather than actual cell biology
2. **Cell Behavior**: Simplified cell-cell interactions and forces, not based on actual biological cell mechanics
3. **Cilia Model**: Simplified periodic force model, not actual cilia beating mechanics
4. **Evolution**: Does not include the evolutionary design algorithm from the paper
5. **Self-Assembly**: Simplified initial configuration, not the complex self-assembly process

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

## For Accurate Xenobots Research

To study actual Xenobots, refer to:
- The original PNAS paper (citation above)
- Follow-up research by the same authors
- Biological cell mechanics literature
- Computational biology models of cell behavior
