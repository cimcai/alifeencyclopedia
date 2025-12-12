"""Avida - Digital evolution platform with more advanced features than Tierra"""

import numpy as np
import random
from ..base import BaseSimulation
from typing import Dict, Any, Optional, List, Tuple


class Avida(BaseSimulation):
    """Avida - Advanced digital evolution platform"""
    
    # Instruction set (expanded from Tierra)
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
    NAND = 12  # Logical NAND
    OR = 13
    AND = 14
    NOT = 15
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Avida simulation
        
        Args:
            config: Configuration dictionary with keys:
                - memory_size: Size of memory (default: 10000)
                - num_creatures: Initial number of creatures (default: 10)
                - instruction_set_size: Number of instructions (default: 16)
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
        
        # Memory and creatures
        self.memory = None
        self.creatures = []
        self.instruction_counts = {}
        self.generation = 0
        
        self.initialize()
    
    def initialize(self):
        """Initialize Avida memory and creatures"""
        # Initialize memory with random instructions
        self.memory = np.random.randint(0, 16, size=self.memory_size, dtype=np.uint8)
        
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
                'registers': [0, 0, 0]  # CPU registers
            })
    
    def _compute_fitness(self, creature: Dict) -> float:
        """Compute fitness for a creature"""
        if self.fitness_function:
            return self.fitness_function(creature, self.memory)
        
        # Default: fitness based on instruction diversity
        code = self.memory[creature['start']:creature['end']]
        unique_instructions = len(np.unique(code))
        return unique_instructions / 16.0  # Normalize
    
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
                    self.memory[mut_pos] = random.randint(0, 15)
        
        self.generation += 1
    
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
            creature['ip'] = (creature['ip'] + 1) % self.memory_size
        elif instruction == self.JMP:
            creature['ip'] = random.randint(creature['start'], creature['end'] - 1)
        elif instruction == self.ADD:
            creature['registers'][0] = (creature['registers'][0] + creature['registers'][1]) % 256
            creature['energy'] += 5
        elif instruction == self.MUL:
            if creature['registers'][0] > 0 and creature['registers'][1] > 0:
                creature['registers'][0] = (creature['registers'][0] * creature['registers'][1]) % 256
                creature['energy'] += 10
            else:
                # MUL is costly if registers are zero
                creature['energy'] -= 5
        elif instruction == self.DIV:
            if creature['registers'][1] > 0:
                creature['registers'][0] = creature['registers'][0] // creature['registers'][1]
                creature['energy'] += 20  # Division is rewarded
        elif instruction == self.NAND:
            creature['registers'][0] = ~(creature['registers'][0] & creature['registers'][1]) & 0xFF
            creature['energy'] += 5
        elif instruction == self.ALLOC:
            if creature['end'] < self.memory_size - 10:
                creature['end'] += 1
                creature['energy'] -= 10
    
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
            'instruction_counts': self.instruction_counts.copy()
        }
    
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of memory state"""
        unique, counts = np.unique(self.memory, return_counts=True)
        probs = counts / self.memory.size
        
        entropy = -np.sum(probs * np.log2(probs + 1e-10))
        return entropy

