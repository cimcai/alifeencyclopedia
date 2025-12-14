"""Tierra - Virtual machine for digital evolution"""

import numpy as np
import random
from ..base import BaseSimulation
from typing import Dict, Any, Optional, List, Tuple


class Tierra(BaseSimulation):
    """Tierra virtual machine - self-replicating programs evolve
    
    Implements template-based addressing using NOP sequences (nop0, nop1)
    as described in Ray (1991) "An approach to the synthesis of life"
    """
    
    # Instruction set (expanded with template addressing)
    # NOP instructions for template matching
    NOP0 = 0   # NOP type 0 (used in templates)
    NOP1 = 1   # NOP type 1 (used in templates)
    
    # Basic instructions
    MOV = 2
    JMP = 3
    CALL = 4
    RET = 5
    
    # Arithmetic/logical
    DIV = 6
    ADD = 7
    SUB = 8
    MUL = 9
    
    # Control flow
    IF = 10
    IFZ = 11   # If zero
    
    # Memory management
    ALLOC = 12
    FREE = 13
    
    # Template-based addressing instructions
    ADRB = 14  # Address backward (find template backward)
    ADRF = 15  # Address forward (find template forward)
    JMPO = 16  # Jump to template (jump to nearest matching template)
    CALLT = 17 # Call template
    
    # Stack operations (for Tierra's cyclic stack)
    PUSH = 18
    POP = 19
    
    # Register operations
    MOVDC = 20  # Move data to counter
    MOVBA = 21  # Move base to accumulator
    SUBAAC = 22 # Subtract accumulator from accumulator, result in accumulator
    SUBCAB = 23 # Subtract base from accumulator, result in counter
    INCA = 24   # Increment accumulator
    
    # Additional instructions (expanding toward 32)
    ZERO = 25   # Put zero in register
    NOT0 = 26   # Put 1 in first bit
    SHL = 27    # Shift left
    SHR = 28    # Shift right
    
    # Maximum instruction value
    MAX_INSTRUCTION = 28
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Tierra VM
        
        Args:
            config: Configuration dictionary with keys:
                - memory_size: Size of memory (default: 10000)
                - num_creatures: Initial number of creatures (default: 10)
                - instruction_set_size: Number of instructions (default: 29, expanded with template addressing)
                - use_template_addressing: Enable template-based addressing (default: True)
                - mutation_rate: Mutation rate per instruction (default: 0.001)
                - slice_quantum: Time slice per creature (default: 100)
        """
        super().__init__(config)
        self.memory_size = self.config.get('memory_size', 10000)
        self.num_creatures = self.config.get('num_creatures', 10)
        self.mutation_rate = self.config.get('mutation_rate', 0.001)
        self.slice_quantum = self.config.get('slice_quantum', 100)
        self.use_template_addressing = self.config.get('use_template_addressing', True)
        
        # Memory and creatures
        self.memory = None
        self.creatures = []  # List of (start, end, instruction_pointer) tuples
        self.instruction_counts = {}  # Track instruction usage
        
        self.initialize()
    
    def initialize(self):
        """Initialize Tierra memory and creatures"""
        # Initialize memory with random instructions (including NOP0/NOP1)
        self.memory = np.random.randint(0, self.MAX_INSTRUCTION + 1, size=self.memory_size, dtype=np.uint8)
        
        # Create initial creatures (programs)
        self.creatures = []
        creature_size = self.memory_size // self.num_creatures
        
        for i in range(self.num_creatures):
            start = i * creature_size
            end = start + creature_size
            ip = start  # Instruction pointer
            self.creatures.append({
                'start': start,
                'end': end,
                'ip': ip,
                'alive': True,
                'energy': 1000,
                'age': 0
            })
    
    def step(self):
        """Perform one step of Tierra simulation"""
        # Execute each creature's program
        new_creatures = []
        
        for creature in self.creatures:
            if not creature['alive']:
                continue
            
            # Execute slice_quantum instructions
            for _ in range(self.slice_quantum):
                if creature['ip'] >= creature['end']:
                    creature['ip'] = creature['start']
                
                instruction = self.memory[creature['ip']]
                self._execute_instruction(creature, instruction)
                creature['ip'] = (creature['ip'] + 1) % self.memory_size
                creature['age'] += 1
                creature['energy'] -= 1
                
                # Check if creature dies
                if creature['energy'] <= 0:
                    creature['alive'] = False
                    break
            
            # Try replication (simplified)
            if creature['alive'] and creature['energy'] > 2000:
                if random.random() < 0.01:  # Replication probability
                    self._replicate_creature(creature, new_creatures)
                    creature['energy'] -= 1000
        
        # Add new creatures
        self.creatures.extend(new_creatures)
        
        # Remove dead creatures
        self.creatures = [c for c in self.creatures if c['alive']]
        
        # Limit population size
        if len(self.creatures) > self.memory_size // 100:
            # Kill oldest creatures
            self.creatures.sort(key=lambda x: x['age'], reverse=True)
            excess = len(self.creatures) - (self.memory_size // 100)
            for i in range(excess):
                self.creatures[i]['alive'] = False
            self.creatures = [c for c in self.creatures if c['alive']]
        
        # Mutations (only if enabled)
        if self.enable_mutations:
            for creature in self.creatures:
                if random.random() < self.mutation_rate * (creature['end'] - creature['start']):
                    mut_pos = random.randint(creature['start'], creature['end'] - 1)
                    self.memory[mut_pos] = random.randint(0, self.MAX_INSTRUCTION)
    
    def apply_mutations(self):
        """Apply mutations: additional mutations beyond those in step()"""
        # Mutations are already handled in step() when enable_mutations is True
        # This method exists for consistency but doesn't add extra mutations
        pass
    
    def _find_template_backward(self, start_pos: int, template: List[int], search_limit: int = 1000) -> Optional[int]:
        """Find template sequence searching backward from start_pos
        
        Args:
            start_pos: Starting position (search backward from here)
            template: List of instruction values to match (e.g., [NOP0, NOP1, NOP0])
            search_limit: Maximum distance to search
        
        Returns:
            Position of template match, or None if not found
        """
        template_len = len(template)
        if template_len == 0:
            return None
        
        # Search backward
        for offset in range(1, min(search_limit, start_pos + 1)):
            pos = (start_pos - offset) % self.memory_size
            
            # Check if template matches at this position
            match = True
            for i, expected in enumerate(template):
                check_pos = (pos + i) % self.memory_size
                if self.memory[check_pos] != expected:
                    match = False
                    break
            
            if match:
                return pos
        
        return None
    
    def _find_template_forward(self, start_pos: int, template: List[int], search_limit: int = 1000) -> Optional[int]:
        """Find template sequence searching forward from start_pos
        
        Args:
            start_pos: Starting position (search forward from here)
            template: List of instruction values to match
            search_limit: Maximum distance to search
        
        Returns:
            Position of template match, or None if not found
        """
        template_len = len(template)
        if template_len == 0:
            return None
        
        # Search forward
        for offset in range(1, search_limit):
            pos = (start_pos + offset) % self.memory_size
            
            # Check if template matches at this position
            match = True
            for i, expected in enumerate(template):
                check_pos = (pos + i) % self.memory_size
                if self.memory[check_pos] != expected:
                    match = False
                    break
            
            if match:
                return pos
        
        return None
    
    def _read_template(self, ip: int, max_length: int = 4) -> List[int]:
        """Read template sequence starting at instruction pointer
        
        Reads NOP sequences (NOP0/NOP1) until a non-NOP instruction is found
        or max_length is reached.
        
        Args:
            ip: Instruction pointer position
            max_length: Maximum template length to read
        
        Returns:
            List of instruction values (NOP0/NOP1 sequence)
        """
        template = []
        for i in range(max_length):
            pos = (ip + i) % self.memory_size
            inst = self.memory[pos]
            if inst == self.NOP0 or inst == self.NOP1:
                template.append(inst)
            else:
                break
        return template
    
    def _execute_instruction(self, creature: Dict, instruction: int):
        """Execute a single instruction"""
        self.instruction_counts[instruction] = self.instruction_counts.get(instruction, 0) + 1
        
        ip = creature['ip']
        
        # NOP instructions (no operation, but used in templates)
        if instruction == self.NOP0 or instruction == self.NOP1:
            pass
        
        # Template-based addressing instructions
        elif instruction == self.ADRB:
            # Address backward: find template backward, store address in accumulator
            # Read template from next few instructions
            template = self._read_template((ip + 1) % self.memory_size)
            if template:
                match_pos = self._find_template_backward(ip, template)
                if match_pos is not None:
                    # Store address in accumulator (simplified: store in creature state)
                    if 'accumulator' not in creature:
                        creature['accumulator'] = 0
                    creature['accumulator'] = match_pos
                    creature['energy'] += 2
                else:
                    creature['energy'] -= 1
        
        elif instruction == self.ADRF:
            # Address forward: find template forward, store address in accumulator
            template = self._read_template((ip + 1) % self.memory_size)
            if template:
                match_pos = self._find_template_forward(ip, template)
                if match_pos is not None:
                    if 'accumulator' not in creature:
                        creature['accumulator'] = 0
                    creature['accumulator'] = match_pos
                    creature['energy'] += 2
                else:
                    creature['energy'] -= 1
        
        elif instruction == self.JMPO:
            # Jump to template: jump to nearest matching template
            template = self._read_template((ip + 1) % self.memory_size)
            if template:
                # Try forward first, then backward
                match_pos = self._find_template_forward(ip, template)
                if match_pos is None:
                    match_pos = self._find_template_backward(ip, template)
                
                if match_pos is not None:
                    creature['ip'] = match_pos
                    creature['energy'] += 2
                else:
                    creature['energy'] -= 1
        
        elif instruction == self.CALLT:
            # Call template: call subroutine at template location
            template = self._read_template((ip + 1) % self.memory_size)
            if template:
                match_pos = self._find_template_forward(ip, template)
                if match_pos is None:
                    match_pos = self._find_template_backward(ip, template)
                
                if match_pos is not None:
                    # Push return address (simplified: store in creature state)
                    if 'call_stack' not in creature:
                        creature['call_stack'] = []
                    creature['call_stack'].append((ip + len(template) + 1) % self.memory_size)
                    creature['ip'] = match_pos
                    creature['energy'] += 2
                else:
                    creature['energy'] -= 1
        
        # Basic instructions
        elif instruction == self.MOV:
            # Move instruction pointer
            creature['ip'] = (creature['ip'] + 1) % self.memory_size
        
        elif instruction == self.JMP:
            # Jump to random location in creature's code (legacy, use JMPO for templates)
            creature['ip'] = random.randint(creature['start'], creature['end'] - 1)
        
        elif instruction == self.CALL:
            # Call subroutine (legacy, use CALLT for templates)
            target = random.randint(creature['start'], creature['end'] - 1)
            if 'call_stack' not in creature:
                creature['call_stack'] = []
            creature['call_stack'].append((ip + 1) % self.memory_size)
            creature['ip'] = target
        
        elif instruction == self.RET:
            # Return from subroutine
            if 'call_stack' in creature and creature['call_stack']:
                creature['ip'] = creature['call_stack'].pop()
            else:
                creature['ip'] = (creature['ip'] + 1) % self.memory_size
        
        # Arithmetic/logical
        elif instruction == self.ADD:
            # Add energy
            creature['energy'] += 10
        
        elif instruction == self.SUB:
            # Subtract energy
            creature['energy'] -= 5
        
        elif instruction == self.MUL:
            # Multiply energy (costly)
            if creature['energy'] > 100:
                creature['energy'] = int(creature['energy'] * 1.1)
                creature['energy'] -= 50
        
        elif instruction == self.DIV:
            # Divide (replication signal)
            creature['energy'] += 5
        
        # Control flow
        elif instruction == self.IF:
            # Conditional (simplified)
            if 'accumulator' in creature and creature['accumulator'] != 0:
                creature['ip'] = (creature['ip'] + 1) % self.memory_size
            else:
                creature['ip'] = (creature['ip'] + 2) % self.memory_size
        
        elif instruction == self.IFZ:
            # If zero
            if 'accumulator' in creature and creature['accumulator'] == 0:
                creature['ip'] = (creature['ip'] + 1) % self.memory_size
            else:
                creature['ip'] = (creature['ip'] + 2) % self.memory_size
        
        # Memory management
        elif instruction == self.ALLOC:
            # Allocate memory (increase size)
            if creature['end'] < self.memory_size - 10:
                creature['end'] += 1
                creature['energy'] -= 10
        
        elif instruction == self.FREE:
            # Free memory (decrease size)
            if creature['end'] > creature['start'] + 10:
                creature['end'] -= 1
                creature['energy'] += 5
        
        # Stack operations
        elif instruction == self.PUSH:
            # Push to stack (simplified: use accumulator)
            if 'stack' not in creature:
                creature['stack'] = []
            if 'accumulator' in creature:
                creature['stack'].append(creature['accumulator'])
            creature['energy'] += 1
        
        elif instruction == self.POP:
            # Pop from stack (simplified: store in accumulator)
            if 'stack' in creature and creature['stack']:
                if 'accumulator' not in creature:
                    creature['accumulator'] = 0
                creature['accumulator'] = creature['stack'].pop()
            creature['energy'] += 1
        
        # Register operations
        elif instruction == self.MOVDC:
            # Move data to counter (simplified)
            if 'accumulator' in creature:
                if 'counter' not in creature:
                    creature['counter'] = 0
                creature['counter'] = creature['accumulator']
        
        elif instruction == self.MOVBA:
            # Move base to accumulator
            if 'base' not in creature:
                creature['base'] = creature['start']
            if 'accumulator' not in creature:
                creature['accumulator'] = 0
            creature['accumulator'] = creature['base']
        
        elif instruction == self.SUBAAC:
            # Subtract accumulator from accumulator, result in accumulator (sets to 0)
            if 'accumulator' in creature:
                creature['accumulator'] = 0
        
        elif instruction == self.SUBCAB:
            # Subtract base from accumulator, result in counter
            if 'accumulator' in creature and 'base' in creature:
                if 'counter' not in creature:
                    creature['counter'] = 0
                creature['counter'] = (creature['accumulator'] - creature['base']) % self.memory_size
        
        elif instruction == self.INCA:
            # Increment accumulator
            if 'accumulator' not in creature:
                creature['accumulator'] = 0
            creature['accumulator'] = (creature['accumulator'] + 1) % self.memory_size
        
        # Additional instructions
        elif instruction == self.ZERO:
            # Put zero in register
            if 'counter' not in creature:
                creature['counter'] = 0
            creature['counter'] = 0
        
        elif instruction == self.NOT0:
            # Put 1 in first bit (set counter to 1)
            if 'counter' not in creature:
                creature['counter'] = 0
            creature['counter'] = 1
        
        elif instruction == self.SHL:
            # Shift left (multiply counter by 2)
            if 'counter' in creature:
                creature['counter'] = (creature['counter'] * 2) % 256
        
        elif instruction == self.SHR:
            # Shift right (divide counter by 2)
            if 'counter' in creature:
                creature['counter'] = creature['counter'] // 2
    
    def _replicate_creature(self, creature: Dict, new_creatures: List):
        """Replicate a creature"""
        # Find free memory space
        used_ranges = [(c['start'], c['end']) for c in self.creatures if c['alive']]
        used_ranges.sort()
        
        size = creature['end'] - creature['start']
        start = None
        
        # Find gap
        for i in range(len(used_ranges) - 1):
            gap_start = used_ranges[i][1]
            gap_end = used_ranges[i+1][0]
            if gap_end - gap_start >= size:
                start = gap_start
                break
        
        if start is None:
            # Try end of memory
            if used_ranges:
                start = used_ranges[-1][1]
            else:
                start = 0
            
            if start + size > self.memory_size:
                return  # No space
        
        # Copy creature's code
        end = start + size
        for i in range(size):
            src_idx = creature['start'] + i
            dst_idx = start + i
            if dst_idx < self.memory_size:
                self.memory[dst_idx] = self.memory[src_idx]
        
        # Create new creature
        new_creature = {
            'start': start,
            'end': end,
            'ip': start,
            'alive': True,
            'energy': creature['energy'] // 2,
            'age': 0
        }
        new_creatures.append(new_creature)
    
    def get_state(self) -> Dict[str, Any]:
        """Get current simulation state"""
        return {
            'memory': self.memory.copy(),
            'num_creatures': len([c for c in self.creatures if c['alive']]),
            'creatures': [c.copy() for c in self.creatures if c['alive']],
            'instruction_counts': self.instruction_counts.copy()
        }
    
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of memory state"""
        # Calculate entropy of instruction distribution
        unique, counts = np.unique(self.memory, return_counts=True)
        probs = counts / self.memory.size
        
        entropy = -np.sum(probs * np.log2(probs + 1e-10))
        return entropy

