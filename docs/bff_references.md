# BFF (BrainFuck Forever) References

## Original Source

The BFF (BrainFuck Forever) computational symbiosis model was originally described in:

**"Computational Life: How Well-formed, Self-replicating Programs Emerge from Simple Interaction"**
- Authors: Ben Laurie and others
- Focus: Emergence of self-replicating programs through simple interactions

## Key Concepts

According to the original BFF model:

1. **Single Tape Storage**: Programs are represented as sequences of Brainfuck instructions stored on a single tape
2. **Program Interaction**: Interactions involve:
   - Randomly selecting two tapes
   - Combining them into a single program
   - Executing the combined program
   - Separating the tapes back into the environment
3. **Self-Modification**: The tape-based storage allows for self-modification
4. **Mutations**: Random mutations occur to facilitate evolution
5. **Cross-Language**: The model has been implemented in multiple languages:
   - **Brainfuck** (original) - Esoteric language with 8 instructions
   - **Forth** - Stack-based language with efficient replication mechanisms
   - **SUBLEQ** - One-instruction set computer (subtract and branch if less than or equal)
   - **Z80** - Z80 CPU emulation showing emergence of digital organisms
   - **Intel 8080** - Intel 8080 CPU emulation demonstrating computational symbiosis

## Related Work

The BFF model is related to other digital evolution systems:

- **Tierra** (Thomas Ray): Digital organisms competing for CPU time and memory
- **Core World**: Self-replicating programs with mutations
- **RAM**: Digital evolution system for studying ecological dynamics

## Implementation Notes

Our implementation adapts the BFF concept to work within the simulation framework:

- Uses a Brainfuck interpreter to execute programs
- Programs form symbiotic relationships based on output complementarity
- Self-replication with mutations
- Fitness-based resource allocation

For the original implementation details, refer to the paper by Ben Laurie.

## Further Reading

- Frontiers in Ecology and Evolution: "Symbiosis in Digital Evolution: Past, Present, and Future"
- Research on computational symbiosis and digital evolution systems

