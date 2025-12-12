"""Tierra - Virtual machine for digital evolution"""

import numpy as np
import random
from ..base import BaseSimulation
from typing import Dict, Any, Optional, List, Tuple


class Tierra(BaseSimulation):
    """Tierra virtual machine - self-replicating programs evolve"""
    
    # Instruction set (simplified)
    NOP = 0
    MOV = 1
    JMP = 2
    CALL = 3
    RET = 4
    DIV = 5
    ADD = 6
    SUB = 7
    MUL = 8
    IF = 9
    ALLOC = 10
    FREE = 11
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Tierra VM
        
        Args:
            config: Configuration dictionary with keys:
                - memory_size: Size of memory (default: 10000)
                - num_creatures: Initial number of creatures (default: 10)
                - instruction_set_size: Number of instructions (default: 12)
                - mutation_rate: Mutation rate per instruction (default: 0.001)
                - slice_quantum: Time slice per creature (default: 100)
        """
        super().__init__(config)
        self.memory_size = self.config.get('memory_size', 10000)
        self.num_creatures = self.config.get('num_creatures', 10)
        self.mutation_rate = self.config.get('mutation_rate', 0.001)
        self.slice_quantum = self.config.get('slice_quantum', 100)
        
        # Memory and creatures
        self.memory = None
        self.creatures = []  # List of (start, end, instruction_pointer) tuples
        self.instruction_counts = {}  # Track instruction usage
        
        self.initialize()
    
    def initialize(self):
        """Initialize Tierra memory and creatures"""
        # Initialize memory with random instructions
        self.memory = np.random.randint(0, 12, size=self.memory_size, dtype=np.uint8)
        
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
                    self.memory[mut_pos] = random.randint(0, 11)
    
    def apply_mutations(self):
        """Apply mutations: additional mutations beyond those in step()"""
        # Mutations are already handled in step() when enable_mutations is True
        # This method exists for consistency but doesn't add extra mutations
        pass
    
    def _execute_instruction(self, creature: Dict, instruction: int):
        """Execute a single instruction"""
        self.instruction_counts[instruction] = self.instruction_counts.get(instruction, 0) + 1
        
        if instruction == self.NOP:
            pass
        elif instruction == self.MOV:
            # Move instruction pointer
            creature['ip'] = (creature['ip'] + 1) % self.memory_size
        elif instruction == self.JMP:
            # Jump to random location in creature's code
            creature['ip'] = random.randint(creature['start'], creature['end'] - 1)
        elif instruction == self.ADD:
            # Add energy
            creature['energy'] += 10
        elif instruction == self.MUL:
            # Multiply energy (costly)
            if creature['energy'] > 100:
                creature['energy'] = int(creature['energy'] * 1.1)
                creature['energy'] -= 50
        elif instruction == self.DIV:
            # Divide (replication signal)
            creature['energy'] += 5
        elif instruction == self.ALLOC:
            # Allocate memory (increase size)
            if creature['end'] < self.memory_size - 10:
                creature['end'] += 1
                creature['energy'] -= 10
    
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

