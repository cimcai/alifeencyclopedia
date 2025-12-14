"""Avida - Digital evolution platform with more advanced features than Tierra"""

import numpy as np
import random
from ..base import BaseSimulation
from typing import Dict, Any, Optional, List, Tuple


class Avida(BaseSimulation):
    """Avida - Advanced digital evolution platform
    
    Implements head-based memory operations and expanded instruction set
    as described in Ofria & Wilke (2004) "Avida: A software platform for research
    in computational evolutionary biology"
    """
    
    # NOP variants for template matching (like Tierra)
    NOP_A = 0
    NOP_B = 1
    NOP_C = 2
    
    # Basic instructions
    MOV = 3
    JMP = 4
    
    # Arithmetic/logical
    ADD = 5
    SUB = 6
    MUL = 7
    DIV = 8
    NAND = 9
    OR = 10
    AND = 11
    NOT = 12
    
    # Control flow
    IF_N_EQU = 13  # If not equal
    IF_LESS = 14   # If less than
    IF_BIT_1 = 15  # If bit 1 is set
    CALL = 16
    RET = 17
    
    # Head operations (key Avida feature)
    H_ALLOC = 18   # Allocate memory for offspring
    H_DIVIDE = 19  # Split parent and offspring
    H_COPY = 20    # Copy from read head to write head
    H_SEARCH = 21  # Search for complement label, set flow-control head
    MOV_HEAD = 22  # Move IP to flow-control head position
    JMP_HEAD = 23  # Advance IP by CX register value
    GET_HEAD = 24  # Write IP position to CX register
    
    # Memory operations
    ALLOC = 25
    FREE = 26
    
    # I/O
    IO = 27        # Input/Output operation
    
    # Additional instructions
    SWAP = 28      # Swap registers
    SHIFT_R = 29   # Shift right
    SHIFT_L = 30   # Shift left
    INC = 31       # Increment
    DEC = 32       # Decrement
    PUSH = 33      # Push to stack
    POP = 34       # Pop from stack
    SWAP_STK = 35  # Swap stack
    
    # Maximum instruction value
    MAX_INSTRUCTION = 35
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Avida simulation
        
        Args:
            config: Configuration dictionary with keys:
                - memory_size: Size of memory (default: 10000)
                - num_creatures: Initial number of creatures (default: 10)
                - instruction_set_size: Number of instructions (default: 36, expanded with head operations)
                - use_head_operations: Enable head-based memory operations (default: True)
                - mutation_rate: Mutation rate per instruction (default: 0.001)
                - slice_quantum: Time slice per creature (default: 100)
                - energy_per_instruction: Energy cost per instruction (default: 1)
                - replication_threshold: Energy needed for replication (default: 2000)
                - fitness_function: Function to compute fitness (default: None)
        """
        super().__init__(config)
        self.memory_size = self.config.get('memory_size', 10000)
        self.num_creatures = self.config.get('num_creatures', 10)
        self.mutation_rate = self.config.get('mutation_rate', 0.001)
        self.slice_quantum = self.config.get('slice_quantum', 100)
        self.energy_per_instruction = self.config.get('energy_per_instruction', 1)
        self.replication_threshold = self.config.get('replication_threshold', 2000)
        self.fitness_function = self.config.get('fitness_function', None)
        self.use_head_operations = self.config.get('use_head_operations', True)
        
        # Memory and creatures
        self.memory = None
        self.creatures = []
        self.instruction_counts = {}
        self.generation = 0
        
        self.initialize()
    
    def initialize(self):
        """Initialize Avida memory and creatures"""
        # Initialize memory with random instructions (expanded instruction set)
        self.memory = np.random.randint(0, self.MAX_INSTRUCTION + 1, size=self.memory_size, dtype=np.uint8)
        
        # Create initial creatures
        self.creatures = []
        creature_size = self.memory_size // self.num_creatures
        
        for i in range(self.num_creatures):
            start = i * creature_size
            end = start + creature_size
            ip = start
            
            self.creatures.append({
                'id': i,
                'start': start,
                'end': end,
                'ip': ip,
                'alive': True,
                'energy': 1000,
                'age': 0,
                'fitness': 0,
                'offspring_count': 0,
                'registers': [0, 0, 0],  # CPU registers: AX, BX, CX
                # Head positions (for head-based operations)
                'read_head': start,      # Read head (for copying)
                'write_head': start,     # Write head (for replication)
                'flow_head': start,      # Flow-control head (for jumps)
                'stack': []              # Call stack
            })
    
    def _compute_fitness(self, creature: Dict) -> float:
        """Compute fitness for a creature"""
        if self.fitness_function:
            return self.fitness_function(creature, self.memory)
        
        # Default: fitness based on instruction diversity
        code = self.memory[creature['start']:creature['end']]
        unique_instructions = len(np.unique(code))
        return unique_instructions / float(self.MAX_INSTRUCTION + 1)  # Normalize
    
    def step(self):
        """Perform one step of Avida simulation"""
        new_creatures = []
        
        for creature in self.creatures:
            if not creature['alive']:
                continue
            
            # Execute slice_quantum instructions
            for _ in range(self.slice_quantum):
                if creature['ip'] >= creature['end']:
                    creature['ip'] = creature['start']
                
                instruction = self.memory[creature['ip']]
                
                # Execute instruction first (may modify energy)
                self._execute_instruction(creature, instruction)
                
                creature['ip'] = (creature['ip'] + 1) % self.memory_size
                creature['age'] += 1
                
                # Energy cost per instruction (after potential gains from instruction)
                creature['energy'] -= self.energy_per_instruction
                
                # Base energy gain per instruction (creatures need energy source to survive)
                # This represents the "soup" providing energy, similar to how Tierra works
                # Tierra survives because ADD (+10) and DIV (+5) instructions provide energy
                # With random code, creatures hit beneficial instructions occasionally
                # For Avida to survive similarly, need base energy gain
                # With 100 instructions/step, ~1.0 gain per instruction = roughly break even
                # This allows survival for many steps, giving time for evolution
                creature['energy'] += 1.0  # Base gain to allow survival (roughly break even)
                
                # Update fitness
                creature['fitness'] = self._compute_fitness(creature)
                
                if creature['energy'] <= 0:
                    creature['alive'] = False
                    break
            
            # Replication
            if creature['alive'] and creature['energy'] > self.replication_threshold:
                if random.random() < 0.01:  # Replication probability
                    new_creature = self._replicate_creature(creature)
                    if new_creature:
                        new_creatures.append(new_creature)
                        creature['energy'] -= self.replication_threshold // 2
                        creature['offspring_count'] += 1
        
        # Add new creatures
        self.creatures.extend(new_creatures)
        
        # Remove dead creatures
        self.creatures = [c for c in self.creatures if c['alive']]
        
        # Limit population
        max_population = self.memory_size // 100
        if len(self.creatures) > max_population:
            # Kill weakest creatures
            self.creatures.sort(key=lambda x: x['fitness'], reverse=True)
            for c in self.creatures[max_population:]:
                c['alive'] = False
            self.creatures = [c for c in self.creatures if c['alive']]
        
        # Mutations (only if enabled)
        if self.enable_mutations:
            for creature in self.creatures:
                if random.random() < self.mutation_rate * (creature['end'] - creature['start']):
                    mut_pos = random.randint(creature['start'], creature['end'] - 1)
                    self.memory[mut_pos] = random.randint(0, self.MAX_INSTRUCTION)
        
        self.generation += 1
    
    def apply_mutations(self):
        """Apply mutations: additional mutations beyond those in step()"""
        # Mutations are already handled in step() when enable_mutations is True
        # This method exists for consistency but doesn't add extra mutations
        pass
    
    def _find_complement_label(self, start_pos: int, label: List[int], search_limit: int = 1000) -> Optional[int]:
        """Find complement label (NOP-A/B/C pattern matching)
        
        In Avida, labels use NOP-A/B/C sequences. Complement means:
        - NOP-A complements NOP-A
        - NOP-B complements NOP-B  
        - NOP-C complements NOP-C
        
        Args:
            start_pos: Starting position
            label: List of NOP instruction values (NOP_A, NOP_B, NOP_C)
            search_limit: Maximum distance to search
        
        Returns:
            Position of complement label, or None if not found
        """
        label_len = len(label)
        if label_len == 0:
            return None
        
        # Search forward from start_pos
        for offset in range(1, search_limit):
            pos = (start_pos + offset) % self.memory_size
            
            # Check if complement label matches
            match = True
            for i, expected in enumerate(label):
                check_pos = (pos + i) % self.memory_size
                inst = self.memory[check_pos]
                # Complement: same NOP type
                if inst != expected:
                    match = False
                    break
            
            if match:
                return pos + label_len  # Return position after label
        
        return None
    
    def _read_label(self, ip: int, max_length: int = 4) -> List[int]:
        """Read NOP label sequence starting at instruction pointer"""
        label = []
        for i in range(max_length):
            pos = (ip + i) % self.memory_size
            inst = self.memory[pos]
            if inst in [self.NOP_A, self.NOP_B, self.NOP_C]:
                label.append(inst)
            else:
                break
        return label
    
    def _execute_instruction(self, creature: Dict, instruction: int):
        """Execute a single instruction"""
        self.instruction_counts[instruction] = self.instruction_counts.get(instruction, 0) + 1
        
        ip = creature['ip']
        regs = creature['registers']  # [AX, BX, CX]
        
        # NOP variants (for template matching)
        if instruction in [self.NOP_A, self.NOP_B, self.NOP_C]:
            pass
        
        # Head operations (key Avida feature)
        elif instruction == self.H_ALLOC:
            # Allocate memory for offspring
            if creature['end'] < self.memory_size - 10:
                creature['end'] += 1
                creature['energy'] -= 10
        
        elif instruction == self.H_DIVIDE:
            # Split parent and offspring (trigger replication)
            # This is handled in step() when energy threshold is reached
            creature['energy'] += 5  # Signal for replication
        
        elif instruction == self.H_COPY:
            # Copy from read head to write head, advance both
            if (creature['read_head'] < self.memory_size and 
                creature['write_head'] < self.memory_size):
                self.memory[creature['write_head']] = self.memory[creature['read_head']]
                creature['read_head'] = (creature['read_head'] + 1) % self.memory_size
                creature['write_head'] = (creature['write_head'] + 1) % self.memory_size
                creature['energy'] += 2
        
        elif instruction == self.H_SEARCH:
            # Search for complement label, set flow-control head
            label = self._read_label((ip + 1) % self.memory_size)
            if label:
                match_pos = self._find_complement_label(ip, label)
                if match_pos is not None:
                    creature['flow_head'] = match_pos
                    creature['energy'] += 2
                else:
                    creature['energy'] -= 1
        
        elif instruction == self.MOV_HEAD:
            # Move IP to flow-control head position
            creature['ip'] = creature['flow_head']
            creature['energy'] += 1
        
        elif instruction == self.JMP_HEAD:
            # Advance IP by CX register value
            jump_amount = regs[2] % self.memory_size
            creature['ip'] = (creature['ip'] + jump_amount) % self.memory_size
            creature['energy'] += 1
        
        elif instruction == self.GET_HEAD:
            # Write IP position to CX register
            regs[2] = creature['ip'] % 256
            creature['energy'] += 1
        
        # Basic instructions
        elif instruction == self.MOV:
            creature['ip'] = (creature['ip'] + 1) % self.memory_size
        
        elif instruction == self.JMP:
            # Jump to random location (legacy, use MOV_HEAD for head-based jumps)
            creature['ip'] = random.randint(creature['start'], creature['end'] - 1)
        
        # Arithmetic/logical
        elif instruction == self.ADD:
            regs[0] = (regs[0] + regs[1]) % 256
            creature['energy'] += 5
        
        elif instruction == self.SUB:
            regs[0] = (regs[0] - regs[1]) % 256
            creature['energy'] += 3
        
        elif instruction == self.MUL:
            if regs[0] > 0 and regs[1] > 0:
                regs[0] = (regs[0] * regs[1]) % 256
                creature['energy'] += 10
            else:
                creature['energy'] -= 5
        
        elif instruction == self.DIV:
            if regs[1] > 0:
                regs[0] = regs[0] // regs[1]
                creature['energy'] += 20
            else:
                creature['energy'] -= 5
        
        elif instruction == self.NAND:
            regs[0] = ~(regs[0] & regs[1]) & 0xFF
            creature['energy'] += 5
        
        elif instruction == self.OR:
            regs[0] = (regs[0] | regs[1]) & 0xFF
            creature['energy'] += 3
        
        elif instruction == self.AND:
            regs[0] = (regs[0] & regs[1]) & 0xFF
            creature['energy'] += 3
        
        elif instruction == self.NOT:
            regs[0] = (~regs[0]) & 0xFF
            creature['energy'] += 2
        
        # Control flow
        elif instruction == self.IF_N_EQU:
            # If AX != BX, skip next instruction
            if regs[0] != regs[1]:
                creature['ip'] = (creature['ip'] + 1) % self.memory_size
            creature['energy'] += 1
        
        elif instruction == self.IF_LESS:
            # If AX < BX, skip next instruction
            if regs[0] < regs[1]:
                creature['ip'] = (creature['ip'] + 1) % self.memory_size
            creature['energy'] += 1
        
        elif instruction == self.IF_BIT_1:
            # If bit 1 of AX is set, skip next instruction
            if regs[0] & 0x02:
                creature['ip'] = (creature['ip'] + 1) % self.memory_size
            creature['energy'] += 1
        
        elif instruction == self.CALL:
            # Call subroutine (push return address, jump)
            if 'stack' not in creature:
                creature['stack'] = []
            creature['stack'].append((ip + 1) % self.memory_size)
            target = random.randint(creature['start'], creature['end'] - 1)
            creature['ip'] = target
            creature['energy'] += 2
        
        elif instruction == self.RET:
            # Return from subroutine
            if 'stack' in creature and creature['stack']:
                creature['ip'] = creature['stack'].pop()
            else:
                creature['ip'] = (creature['ip'] + 1) % self.memory_size
            creature['energy'] += 1
        
        # Memory operations
        elif instruction == self.ALLOC:
            if creature['end'] < self.memory_size - 10:
                creature['end'] += 1
                creature['energy'] -= 10
        
        elif instruction == self.FREE:
            if creature['end'] > creature['start'] + 10:
                creature['end'] -= 1
                creature['energy'] += 5
        
        # I/O
        elif instruction == self.IO:
            # Input/Output operation (simplified)
            creature['energy'] += 1
        
        # Additional instructions
        elif instruction == self.SWAP:
            # Swap AX and BX
            regs[0], regs[1] = regs[1], regs[0]
            creature['energy'] += 1
        
        elif instruction == self.SHIFT_R:
            # Shift right
            regs[0] = regs[0] >> 1
            creature['energy'] += 1
        
        elif instruction == self.SHIFT_L:
            # Shift left
            regs[0] = (regs[0] << 1) & 0xFF
            creature['energy'] += 1
        
        elif instruction == self.INC:
            # Increment AX
            regs[0] = (regs[0] + 1) % 256
            creature['energy'] += 1
        
        elif instruction == self.DEC:
            # Decrement AX
            regs[0] = (regs[0] - 1) % 256
            creature['energy'] += 1
        
        elif instruction == self.PUSH:
            # Push AX to stack
            if 'stack' not in creature:
                creature['stack'] = []
            creature['stack'].append(regs[0])
            creature['energy'] += 1
        
        elif instruction == self.POP:
            # Pop from stack to AX
            if 'stack' in creature and creature['stack']:
                regs[0] = creature['stack'].pop()
            creature['energy'] += 1
        
        elif instruction == self.SWAP_STK:
            # Swap top two stack elements
            if 'stack' in creature and len(creature['stack']) >= 2:
                creature['stack'][-1], creature['stack'][-2] = creature['stack'][-2], creature['stack'][-1]
            creature['energy'] += 1
    
    def _replicate_creature(self, parent: Dict) -> Optional[Dict]:
        """Replicate a creature"""
        # Find free memory space
        used_ranges = [(c['start'], c['end']) for c in self.creatures if c['alive']]
        used_ranges.sort()
        
        size = parent['end'] - parent['start']
        start = None
        
        # Find gap
        for i in range(len(used_ranges) - 1):
            gap_start = used_ranges[i][1]
            gap_end = used_ranges[i+1][0]
            if gap_end - gap_start >= size:
                start = gap_start
                break
        
        if start is None:
            if used_ranges:
                start = used_ranges[-1][1]
            else:
                start = 0
            
            if start + size > self.memory_size:
                return None
        
        # Copy code
        end = start + size
        for i in range(size):
            src_idx = parent['start'] + i
            dst_idx = start + i
            if dst_idx < self.memory_size:
                self.memory[dst_idx] = self.memory[src_idx]
        
        # Create new creature
        new_creature = {
            'id': len(self.creatures),
            'start': start,
            'end': end,
            'ip': start,
            'alive': True,
            'energy': parent['energy'] // 2,
            'age': 0,
            'fitness': 0,
            'offspring_count': 0,
            'registers': [0, 0, 0]
        }
        
        return new_creature
    
    def get_state(self) -> Dict[str, Any]:
        """Get current simulation state"""
        return {
            'memory': self.memory.copy(),
            'num_creatures': len([c for c in self.creatures if c['alive']]),
            'creatures': [c.copy() for c in self.creatures if c['alive']],
            'generation': self.generation,
            'avg_fitness': np.mean([c['fitness'] for c in self.creatures if c['alive']]) if self.creatures else 0,
            'instruction_counts': self.instruction_counts.copy(),
            'instruction_set_size': self.MAX_INSTRUCTION + 1
        }
    
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of memory state"""
        unique, counts = np.unique(self.memory, return_counts=True)
        probs = counts / self.memory.size
        
        entropy = -np.sum(probs * np.log2(probs + 1e-10))
        return entropy

