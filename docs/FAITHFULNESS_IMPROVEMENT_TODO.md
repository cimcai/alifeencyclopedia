# Faithfulness Improvement TODO

This document tracks tasks to improve the faithfulness of our implementations to their original specifications.

**Priority Levels:**
- 🔴 **High**: Core features missing, significantly impacts behavior
- 🟡 **Medium**: Important features that enhance accuracy
- 🟢 **Low**: Nice-to-have improvements, polish

---

## 🔴 High Priority

### 1. BFF: Implement Primordial Soup Mode

**Current Status**: ⭐⭐⭐ (Moderately Faithful)  
**Target**: ⭐⭐⭐⭐⭐ (Highly Faithful)

**Missing Feature**: The original BFF paper uses a "primordial soup" interaction model where programs combine, execute, and split. Our implementation uses fitness-based symbiosis instead.

**Tasks**:
- [ ] Implement `primordial_soup_mode` flag (already exists, needs implementation)
- [ ] Add primordial soup interaction logic:
  - [ ] Random pair selection (A, B)
  - [ ] Program concatenation (AB or BA)
  - [ ] Combined program execution (self-modifies)
  - [ ] Result splitting back into two 64-byte programs
- [ ] Remove fitness-based selection when in primordial soup mode
- [ ] Support large populations (2^17 programs as in paper)
- [ ] Test self-replicator emergence in primordial soup mode
- [ ] Update documentation to explain primordial soup vs symbiosis modes

**Files to Modify**:
- `simulations/symbiosis/bff.py`
- `simulations/symbiosis/interpreters.py` (may need tape access for self-modification)
- `docs/bff_references.md` (update implementation notes)

**Estimated Effort**: Medium-High (requires significant refactoring of interaction model)

---

### 2. Tierra: Add Template-Based Addressing

**Current Status**: ⭐⭐ (Loosely Faithful)  
**Target**: ⭐⭐⭐⭐ (Mostly Faithful)

**Missing Feature**: Tierra's most distinctive feature is template-based addressing using NOP sequences instead of numeric addresses.

**Tasks**:
- [ ] Add NOP instructions (nop0, nop1) to instruction set
- [ ] Implement template matching:
  - [ ] Pattern matching for NOP sequences
  - [ ] Find nearest matching template in memory
  - [ ] Template-based jump instructions
- [ ] Update instruction set to include template-based operations:
  - [ ] `jmpo nop1 nop0 nop1` → jump to nearest `nop0 nop1 nop0`
  - [ ] Template-based memory addressing
- [ ] Expand instruction set closer to original 32 instructions
- [ ] Add cyclic stack (10 locations) for memory operations
- [ ] Test template-based addressing with example programs
- [ ] Update documentation with template addressing examples

**Files to Modify**:
- `simulations/tierra/tierra.py` (major refactor)
- `docs/citations.md` (add Tierra reference details)

**Estimated Effort**: High (core VM mechanics need redesign)

---

### 3. Avida: Expand Instruction Set and Add Head Operations

**Current Status**: ⭐⭐ (Loosely Faithful)  
**Target**: ⭐⭐⭐⭐ (Mostly Faithful)

**Missing Features**: 
- Head-based memory operations (h-alloc, h-divide, h-copy, h-search, mov-head, etc.)
- Expanded instruction set (16 → 38+ instructions)
- Template matching (nop-A, nop-B, nop-C)

**Tasks**:
- [ ] Add head-based instructions:
  - [ ] `h-alloc`: Allocate memory using head
  - [ ] `h-divide`: Divide using head markers
  - [ ] `h-copy`: Copy using head markers
  - [ ] `h-search`: Search for template using head
  - [ ] `mov-head`: Move head pointer
  - [ ] `jmp-head`: Jump to head location
  - [ ] `get-head`: Get head position
- [ ] Add NOP variants for template matching:
  - [ ] `nop-A`, `nop-B`, `nop-C`
- [ ] Add control flow instructions:
  - [ ] `call`, `return`
  - [ ] `if-label`, `if-n-equ`, `if-less`, `if-bit-1`
- [ ] Add I/O operations:
  - [ ] `IO` instruction
- [ ] Add remaining instructions from original set (38+ total)
- [ ] Implement head-based replication mechanism
- [ ] Test with computational tasks (NAND, EQU, etc.)
- [ ] Update fitness functions to match Avida's task-based fitness

**Files to Modify**:
- `simulations/avida/avida.py` (major expansion)
- `docs/citations.md` (add Avida reference details)

**Estimated Effort**: High (significant expansion of instruction set and VM)

---

## 🟡 Medium Priority

### 4. Langton's Loops: Implement Full Transition Table

**Current Status**: ⭐⭐ (Loosely Faithful)  
**Target**: ⭐⭐⭐⭐ (Mostly Faithful)

**Missing Feature**: Full 219-rule transition table for 8-state cellular automaton.

**Tasks**:
- [ ] Research/obtain full Langton's Loops transition table
- [ ] Implement 8-state system (currently using 4 states)
- [ ] Create transition table lookup:
  - [ ] 219 transition rules
  - [ ] Neighborhood pattern matching
- [ ] Implement proper loop initialization patterns
- [ ] Test self-replication with full rules
- [ ] Verify replication matches original behavior
- [ ] Update documentation with transition table details

**Files to Modify**:
- `simulations/cellular_automata/langton_loops.py` (major rewrite)
- `docs/citations.md` (add Langton reference details)

**Estimated Effort**: Medium (requires finding/implementing full transition table)

---

### 5. Lenia: Add Multiple Kernels and Species

**Current Status**: ⭐⭐⭐ (Moderately Faithful)  
**Target**: ⭐⭐⭐⭐ (Mostly Faithful)

**Missing Features**: Multiple interaction kernels, multiple species, advanced growth functions.

**Tasks**:
- [ ] Implement multiple kernel types:
  - [ ] Circular kernels
  - [ ] Toroidal kernels
  - [ ] Custom kernel shapes
- [ ] Add multiple species support:
  - [ ] Different parameters per species
  - [ ] Species-specific kernels
  - [ ] Species interactions
- [ ] Expand growth functions:
  - [ ] Multiple bell curves
  - [ ] Asymmetric growth functions
  - [ ] Custom growth curves
- [ ] Add parameter sweep functionality
- [ ] Test with known Lenia patterns/organisms
- [ ] Update documentation with multi-species examples

**Files to Modify**:
- `simulations/lenia/lenia.py` (expand kernel/growth system)
- `configs/simulations.yaml` (add multi-species configs)

**Estimated Effort**: Medium (requires kernel system redesign)

---

### 6. BFF: Verify Extended Brainfuck Implementation

**Current Status**: ⭐⭐⭐ (Moderately Faithful)  
**Target**: ⭐⭐⭐⭐ (Mostly Faithful)

**Tasks**:
- [ ] Verify instruction set matches paper exactly:
  - [ ] 10 valid instructions + zero byte
  - [ ] Correct head0/head1 operations
  - [ ] Copy operations (`.`, `,`) work correctly
- [ ] Test self-modification during execution
- [ ] Verify random character injection (uniform 0-255 bytes)
- [ ] Test with known replicator patterns (if available)
- [ ] Compare behavior with paper's examples
- [ ] Update documentation with verification results

**Files to Modify**:
- `simulations/symbiosis/bff.py`
- `simulations/symbiosis/interpreters.py`
- `docs/bff_references.md`

**Estimated Effort**: Low-Medium (mostly verification/testing)

---

## 🟢 Low Priority

### 7. Wireworld: Verify Exact Rule Implementation

**Current Status**: ⭐⭐⭐⭐ (Mostly Faithful)  
**Target**: ⭐⭐⭐⭐⭐ (Highly Faithful)

**Tasks**:
- [ ] Compare our transition rules with original Silverman specification
- [ ] Verify boundary handling matches original
- [ ] Test with known Wireworld circuits
- [ ] Document any differences found

**Files to Modify**:
- `simulations/cellular_automata/wireworld.py`
- `docs/citations.md`

**Estimated Effort**: Low (mostly verification)

---

### 8. Boids: Fine-tune Parameters

**Current Status**: ⭐⭐⭐⭐ (Mostly Faithful)  
**Target**: ⭐⭐⭐⭐⭐ (Highly Faithful)

**Tasks**:
- [ ] Compare parameters with Reynolds' original examples
- [ ] Fine-tune force weights to match paper
- [ ] Test with known flocking scenarios
- [ ] Document parameter choices

**Files to Modify**:
- `simulations/boids/boids.py`
- `configs/simulations.yaml`

**Estimated Effort**: Low (parameter tuning)

---

### 9. Stringmol: Verify Reaction Rules

**Current Status**: ⭐⭐⭐ (Moderately Faithful)  
**Target**: ⭐⭐⭐⭐ (Mostly Faithful)

**Tasks**:
- [ ] Obtain full Hutton (2017) paper specification
- [ ] Compare our reaction rules with original
- [ ] Verify catalysis mechanism matches paper
- [ ] Test with known Stringmol examples
- [ ] Update implementation if needed

**Files to Modify**:
- `simulations/stringmol/stringmol.py`
- `docs/citations.md`

**Estimated Effort**: Low-Medium (requires paper access)

---

## 📋 Implementation Order Recommendation

1. **BFF Primordial Soup** (High) - Most impactful, improves from ⭐⭐⭐ to ⭐⭐⭐⭐⭐
2. **Tierra Template Addressing** (High) - Core feature, improves from ⭐⭐ to ⭐⭐⭐⭐
3. **Avida Head Operations** (High) - Major expansion, improves from ⭐⭐ to ⭐⭐⭐⭐
4. **Langton's Loops Transition Table** (Medium) - Improves from ⭐⭐ to ⭐⭐⭐⭐
5. **Lenia Multiple Kernels** (Medium) - Improves from ⭐⭐⭐ to ⭐⭐⭐⭐
6. **BFF Verification** (Medium) - Ensures correctness
7. **Wireworld/Boids/Stringmol** (Low) - Polish and verification

---

## 📝 Notes

### Xenobots
- **Status**: ⭐ (Conceptual Only)
- **Decision Needed**: Should we improve Xenobots faithfulness, or keep it as a simplified conceptual model?
- **Recommendation**: Keep as conceptual unless there's specific need for biological accuracy (would require VoxCad integration, CPPN implementation, etc.)

### Testing Strategy
- For each improvement, add tests comparing behavior with original specifications
- Create test cases from original papers where available
- Document expected vs. actual behavior

### Documentation Updates
- Update `docs/implementation_faithfulness_assessment.md` as improvements are made
- Add "Implementation Notes" sections explaining any remaining simplifications
- Link to original papers for full specifications

---

## 🎯 Success Criteria

- **BFF**: Self-replicators emerge in primordial soup mode
- **Tierra**: Template-based addressing works for memory operations
- **Avida**: Head-based replication and 38+ instructions functional
- **Langton's Loops**: Loops self-replicate using full transition table
- **Lenia**: Multiple species with different kernels coexist

---

## 📚 Resources Needed

- [ ] Access to full Langton's Loops transition table
- [ ] Full Tierra specification (Ray 1991 paper)
- [ ] Full Avida instruction set documentation (Ofria & Wilke 2004)
- [ ] Stringmol paper (Hutton 2017) for reaction rules
- [ ] Test cases/examples from original papers

---

**Last Updated**: 2024-12-14  
**Next Review**: After completing first high-priority item
