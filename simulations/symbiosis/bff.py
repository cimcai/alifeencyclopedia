"""BFF (BrainFuck Forever) - Computational Symbiosis Model

Based on the original BFF model described in:
"Computational Life: How Well-formed, Self-replicating Programs Emerge from Simple Interaction"
by Ben Laurie and others.

The original BFF model uses a single tape where programs interact by combining,
executing, and separating. This implementation adapts the concept for the simulation framework.

Original implementations exist in:
- Brainfuck
- Forth
- SUBLEQ
- Z80 CPU emulation
- Intel 8080 CPU emulation
"""

import numpy as np
import random
from ..base import BaseSimulation
from typing import Dict, Any, Optional, List, Tuple
from .interpreters import (
    BrainfuckInterpreter, ForthInterpreter, SUBLEQInterpreter,
    Z80Emulator, Intel8080Emulator
)


class BFFSymbiosis(BaseSimulation):
    """BFF (BrainFuck Forever) - Computational Symbiosis using multiple languages"""
    
    LANGUAGE_INTERPRETERS = {
        'brainfuck': BrainfuckInterpreter,
        'forth': ForthInterpreter,
        'subleq': SUBLEQInterpreter,
        'z80': Z80Emulator,
        '8080': Intel8080Emulator
    }
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize BFF Symbiosis simulation
        
        Args:
            config: Configuration dictionary with keys:
                - num_programs: Number of programs (default: 20)
                - language: 'brainfuck', 'forth', 'subleq', 'z80', '8080' (default: 'brainfuck')
                - memory_size: Interpreter memory size (default: 30000)
                - max_code_length: Maximum program length (default: 100)
                - mutation_rate: Mutation rate per instruction (default: 0.01)
                - replication_threshold: Resources needed for replication (default: 1000)
                - symbiosis_benefit: Benefit from symbiotic relationships (default: 0.1)
                - initial_code: Initial programs or None for random
        """
        super().__init__(config)
        self.num_programs = self.config.get('num_programs', 20)
        self.language = self.config.get('language', 'brainfuck').lower()
        self.memory_size = self.config.get('memory_size', 30000)
        self.max_code_length = self.config.get('max_code_length', 100)
        self.mutation_rate = self.config.get('mutation_rate', 0.01)
        self.replication_threshold = self.config.get('replication_threshold', 1000)
        self.symbiosis_benefit = self.config.get('symbiosis_benefit', 0.1)
        
        if self.language not in self.LANGUAGE_INTERPRETERS:
            raise ValueError(f"Unknown language: {self.language}. Choose from {list(self.LANGUAGE_INTERPRETERS.keys())}")
        
        # Create interpreter based on language
        interpreter_class = self.LANGUAGE_INTERPRETERS[self.language]
        if self.language in ['z80', '8080']:
            self.interpreter = interpreter_class(memory_size=self.memory_size)
        elif self.language == 'forth':
            self.interpreter = interpreter_class(stack_size=1000, memory_size=self.memory_size)
        else:
            self.interpreter = interpreter_class(memory_size=self.memory_size)
        
        self.programs = []
        self.shared_memory = {}
        
        self.initialize()
    
    def _get_instruction_set(self) -> List[str]:
        """Get instruction set for the current language"""
        if self.language == 'brainfuck':
            return ['>', '<', '+', '-', '.', ',', '[', ']']
        elif self.language == 'forth':
            return ['+', '-', '*', '/', 'DUP', 'DROP', 'SWAP', 'OVER', 'ROT', '.', 'EMIT', '!', '@', '>', '<', '=']
        elif self.language == 'subleq':
            # SUBLEQ uses integers, not characters
            return list(range(-10, 11))  # Small integers for addresses
        elif self.language in ['z80', '8080']:
            # Machine code bytes
            return list(range(256))
        return []
    
    def _generate_random_code(self, length: int) -> Any:
        """Generate random code for the current language"""
        if self.language == 'subleq':
            # SUBLEQ programs are sequences of integers (3 per instruction)
            return [random.randint(-10, 100) for _ in range(length * 3)]
        elif self.language in ['z80', '8080']:
            # Machine code bytes
            return bytes([random.randint(0, 255) for _ in range(length)])
        else:
            # String-based languages
            instruction_set = self._get_instruction_set()
            return ''.join(random.choices(instruction_set, k=length))
    
    def initialize(self):
        """Initialize programs"""
        self.programs = []
        initial_code = self.config.get('initial_code', None)
        
        for i in range(self.num_programs):
            if initial_code and i < len(initial_code):
                code = initial_code[i]
            else:
                length = random.randint(10, self.max_code_length // 2)
                code = self._generate_random_code(length)
            
            program = {
                'id': i,
                'code': code,
                'resources': 500.0,
                'age': 0,
                'alive': True,
                'partners': [],
                'output_history': [],
                'fitness': 0.0
            }
            self.programs.append(program)
    
    def _execute_program(self, program: Dict) -> Tuple[List[int], bool]:
        """Execute a program and return output"""
        try:
            if self.language == 'brainfuck':
                output, steps, success = self.interpreter.execute(
                    program['code'],
                    max_steps=1000
                )
            elif self.language == 'forth':
                output, steps, success = self.interpreter.execute(
                    program['code'],
                    max_steps=1000
                )
            elif self.language == 'subleq':
                output, steps, success = self.interpreter.execute(
                    program['code'],
                    max_steps=1000
                )
            elif self.language in ['z80', '8080']:
                if isinstance(program['code'], str):
                    code_bytes = bytes([ord(c) for c in program['code']])
                elif isinstance(program['code'], list):
                    code_bytes = bytes([b % 256 for b in program['code']])
                else:
                    code_bytes = program['code']
                output, steps, success = self.interpreter.execute(
                    code_bytes,
                    max_steps=1000
                )
            else:
                return ([], False)
            
            return (output, success)
        except:
            return ([], False)
    
    def _calculate_fitness(self, program: Dict) -> float:
        """Calculate fitness based on program behavior"""
        output, success = self._execute_program(program)
        
        if not success:
            return 0.0
        
        if len(output) == 0:
            return 0.1
        
        unique_outputs = len(set(output))
        output_diversity = unique_outputs / max(len(output), 1)
        
        # Code efficiency (shorter is better if it produces output)
        code_length = len(program['code']) if isinstance(program['code'], (str, list, bytes)) else 100
        code_efficiency = 1.0 / max(code_length, 1)
        
        fitness = output_diversity * 0.7 + code_efficiency * 0.3
        return fitness
    
    def _check_symbiosis(self, prog1: Dict, prog2: Dict) -> bool:
        """Check if two programs can form symbiotic relationship"""
        output1, success1 = self._execute_program(prog1)
        output2, success2 = self._execute_program(prog2)
        
        if not (success1 and success2):
            return False
        
        if len(output1) > 0 and len(output2) > 0:
            overlap = len(set(output1) & set(output2))
            total_unique = len(set(output1) | set(output2))
            
            if total_unique > 0:
                complementarity = 1.0 - (overlap / total_unique)
                return complementarity > 0.3
        
        return False
    
    def step(self):
        """Perform one step of BFF simulation"""
        for program in self.programs:
            if not program['alive']:
                continue
            
            output, success = self._execute_program(program)
            program['output_history'].append(output)
            program['fitness'] = self._calculate_fitness(program)
            
            resource_gain = program['fitness'] * 10
            program['resources'] += resource_gain
            
            # Symbiotic benefits
            for partner_id in program['partners']:
                partner = next((p for p in self.programs if p['id'] == partner_id and p['alive']), None)
                if partner:
                    symbiosis_bonus = self.symbiosis_benefit * program['fitness'] * partner['fitness']
                    program['resources'] += symbiosis_bonus
                    partner['resources'] += symbiosis_bonus
            
            program['resources'] -= 1.0
            program['age'] += 1
            
            if program['resources'] <= 0:
                program['alive'] = False
                for partner_id in program['partners']:
                    partner = next((p for p in self.programs if p['id'] == partner_id), None)
                    if partner and program['id'] in partner['partners']:
                        partner['partners'].remove(program['id'])
                program['partners'] = []
            
            # Form new partnerships
            for other_program in self.programs:
                if (other_program['id'] != program['id'] and 
                    other_program['alive'] and
                    other_program['id'] not in program['partners']):
                    
                    if self._check_symbiosis(program, other_program):
                        program['partners'].append(other_program['id'])
                        other_program['partners'].append(program['id'])
            
            # Replication
            if program['resources'] > self.replication_threshold and random.random() < 0.01:
                self._replicate_program(program)
        
        self.programs = [p for p in self.programs if p['alive']]
        
        # Mutations
        for program in self.programs:
            if random.random() < self.mutation_rate * len(str(program['code'])):
                self._mutate_program(program)
    
    def _mutate_program(self, program: Dict):
        """Mutate a program's code"""
        if self.language == 'subleq':
            code = program['code'].copy() if isinstance(program['code'], list) else list(program['code'])
            if len(code) == 0:
                return
            mutation_type = random.choice(['insert', 'delete', 'replace'])
            instruction_set = self._get_instruction_set()
            
            if mutation_type == 'insert' and len(code) < self.max_code_length * 3:
                pos = random.randint(0, len(code))
                code.insert(pos, random.choice(instruction_set))
            elif mutation_type == 'delete' and len(code) > 3:
                pos = random.randint(0, len(code) - 1)
                code.pop(pos)
            elif mutation_type == 'replace':
                pos = random.randint(0, len(code) - 1)
                code[pos] = random.choice(instruction_set)
            
            program['code'] = code
        
        elif self.language in ['z80', '8080']:
            code = list(program['code']) if isinstance(program['code'], bytes) else program['code']
            if len(code) == 0:
                return
            mutation_type = random.choice(['insert', 'delete', 'replace'])
            
            if mutation_type == 'insert' and len(code) < self.max_code_length:
                pos = random.randint(0, len(code))
                code.insert(pos, random.randint(0, 255))
            elif mutation_type == 'delete' and len(code) > 1:
                pos = random.randint(0, len(code) - 1)
                code.pop(pos)
            elif mutation_type == 'replace':
                pos = random.randint(0, len(code) - 1)
                code[pos] = random.randint(0, 255)
            
            program['code'] = bytes(code) if isinstance(program['code'], bytes) else code
        
        else:  # String-based languages
            code = list(program['code'])
            if len(code) == 0:
                return
            mutation_type = random.choice(['insert', 'delete', 'replace'])
            instruction_set = self._get_instruction_set()
            
            if mutation_type == 'insert' and len(code) < self.max_code_length:
                pos = random.randint(0, len(code))
                code.insert(pos, random.choice(instruction_set))
            elif mutation_type == 'delete' and len(code) > 1:
                pos = random.randint(0, len(code) - 1)
                code.pop(pos)
            elif mutation_type == 'replace':
                pos = random.randint(0, len(code) - 1)
                code[pos] = random.choice(instruction_set)
            
            program['code'] = ''.join(code)
    
    def _replicate_program(self, parent: Dict):
        """Replicate a program"""
        new_code = parent['code']
        
        if isinstance(new_code, list):
            new_code = new_code.copy()
        elif isinstance(new_code, bytes):
            new_code = bytearray(new_code)
        else:
            new_code = str(new_code)
        
        if random.random() < self.mutation_rate:
            temp_prog = {'code': new_code}
            self._mutate_program(temp_prog)
            new_code = temp_prog['code']
        
        if isinstance(new_code, bytearray):
            new_code = bytes(new_code)
        
        new_program = {
            'id': len(self.programs),
            'code': new_code,
            'resources': parent['resources'] / 2,
            'age': 0,
            'alive': True,
            'partners': [],
            'output_history': [],
            'fitness': 0.0
        }
        
        self.programs.append(new_program)
        parent['resources'] -= self.replication_threshold // 2
    
    def get_state(self) -> Dict[str, Any]:
        """Get current simulation state"""
        alive_programs = [p for p in self.programs if p['alive']]
        
        code_lengths = []
        for p in alive_programs:
            if isinstance(p['code'], (str, list, bytes)):
                code_lengths.append(len(p['code']))
            else:
                code_lengths.append(0)
        
        return {
            'language': self.language,
            'programs': [
                {
                    'id': p['id'],
                    'code_length': len(p['code']) if isinstance(p['code'], (str, list, bytes)) else 0,
                    'resources': p['resources'],
                    'fitness': p['fitness'],
                    'num_partners': len(p['partners']),
                    'age': p['age']
                }
                for p in alive_programs
            ],
            'num_programs': len(alive_programs),
            'avg_fitness': np.mean([p['fitness'] for p in alive_programs]) if alive_programs else 0,
            'num_partnerships': sum(len(p['partners']) for p in alive_programs) // 2,
            'avg_code_length': np.mean(code_lengths) if code_lengths else 0
        }
    
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of program population"""
        if not self.programs:
            return 0.0
        
        alive_programs = [p for p in self.programs if p['alive']]
        if not alive_programs:
            return 0.0
        
        # Calculate entropy based on language type
        if self.language in ['z80', '8080']:
            all_bytes = []
            for program in alive_programs:
                if isinstance(program['code'], bytes):
                    all_bytes.extend(list(program['code']))
                elif isinstance(program['code'], (str, list)):
                    all_bytes.extend([ord(c) if isinstance(c, str) else c for c in program['code']])
        elif self.language == 'subleq':
            all_values = []
            for program in alive_programs:
                if isinstance(program['code'], list):
                    all_values.extend(program['code'])
        else:
            all_instructions = []
            for program in alive_programs:
                if isinstance(program['code'], str):
                    all_instructions.extend(list(program['code']))
        
        if self.language in ['z80', '8080']:
            data = all_bytes
        elif self.language == 'subleq':
            data = all_values
        else:
            data = all_instructions
        
        if not data:
            return 0.0
        
        unique, counts = np.unique(data, return_counts=True)
        probs = counts / len(data)
        
        entropy = -np.sum(probs * np.log2(probs + 1e-10))
        return entropy
