# BFF (BrainFuck Forever) References

## Original Source

**Agüera y Arcas, B., Alakuijala, J., Evans, J., Laurie, B., Mordvintsev, A., Niklasson, E., Randazzo, E., & Versari, L.** (2024). Computational Life: How Well-formed, Self-replicating Programs Emerge from Simple Interaction. arXiv:2406.19108  
DOI: [10.48550/arXiv.2406.19108](https://doi.org/10.48550/arXiv.2406.19108)  
Paper: [https://arxiv.org/abs/2406.19108](https://arxiv.org/abs/2406.19108)

## Extended Brainfuck (BFF) Specification

The paper describes an **extended Brainfuck variant** where data and instruction tapes are the **same** (self-modifying programs). This is fundamentally different from standard Brainfuck.

### Key Differences from Standard Brainfuck

1. **Single Unified Tape**: Data and instructions are stored on the same tape (self-modifying)
2. **Two Heads**: head0 (data pointer) and head1 (write pointer)
3. **No I/O Streams**: Input/output replaced with copy operations between heads
4. **Modified Instruction Set**: Different from standard Brainfuck

### BFF Instruction Set

The complete instruction set (10 valid instructions + 1 zero byte):

- `<` head0 = head0 - 1
- `>` head0 = head0 + 1  
- `{` head1 = head1 - 1
- `}` head1 = head1 + 1
- `-` tape[head0] = tape[head0] - 1
- `+` tape[head0] = tape[head0] + 1
- `.` tape[head1] = tape[head0] (copy from head0 to head1)
- `,` tape[head0] = tape[head1] (copy from head1 to head0)
- `[` if (tape[head0] == 0): jump forwards to matching `]`
- `]` if (tape[head0] != 0): jump backwards to matching `[`
- Any other character = no-operation (NOP)

**Important**: Only 10 characters are valid instructions. The zero byte (0x00) is used to exit loops. The remaining 245 possible byte values can be used to store data.

### Primordial Soup Simulation

According to the paper:

1. **Program Size**: Each program is 64 bytes (1 byte per character)
2. **Initialization**: Programs randomly initialized from uniform distribution over all 256 possible bytes
3. **Population**: Usually 2^17 programs in the "primordial soup"
4. **Interactions**: 
   - Random ordered pairs (A, B) selected
   - Programs concatenated: AB or BA
   - Combined program executed (modifies itself)
   - Result split back into two 64-byte programs
5. **Self-Modification**: Programs modify themselves during execution
6. **No Fitness Function**: No explicit fitness - programs just interact
7. **Mutations**: Optional background random mutations

### Self-Replication

Self-replicators emerge as autocatalytic reactions:
- S (self-replicator) + F (food/other program) → 2·S
- The self-replicator uses the other program as "real estate" to copy itself

## Related Work

The BFF model is related to other digital evolution systems:

- **Tierra** (Thomas Ray): Digital organisms competing for CPU time and memory
- **Core World**: Self-replicating programs with mutations
- **RAM**: Digital evolution system for studying ecological dynamics

## Implementation Notes

Our implementation supports both modes:

### Symbiosis Mode (Default)
- Uses a Brainfuck interpreter to execute programs
- Programs form symbiotic relationships based on output complementarity
- Self-replication with mutations
- Fitness-based resource allocation

### Primordial Soup Mode (Implemented)
- **Primordial soup interaction model**: Programs combine, execute, and split
- Random pair selection (A, B)
- Program concatenation (AB or BA)
- Combined program execution (self-modifies)
- Result split back into two 64-byte programs
- **No fitness function**: Programs just interact (as in original paper)
- Optional background mutations
- Self-replicator detection (autocatalytic reactions: S + F → 2·S)

To enable primordial soup mode, set `primordial_soup_mode=True` in the configuration.

### Random Character Injection

According to the original paper, the BFF model for Brainfuck uses **random character injection** in the seed data - meaning the initial programs can contain ANY characters, not just the standard Brainfuck instruction set. This allows for more diverse initial conditions and enables programs to evolve beyond the standard 8-instruction Brainfuck language.

The standard Brainfuck instruction set is: `> < + - . , [ ]`

But in BFF, random characters (including non-instruction characters) are injected into the seed programs, allowing the system to discover which characters are useful through evolution.

For the original implementation details, refer to the paper by Ben Laurie.

## Further Reading

- Frontiers in Ecology and Evolution: "Symbiosis in Digital Evolution: Past, Present, and Future"
- Research on computational symbiosis and digital evolution systems

