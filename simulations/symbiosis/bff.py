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
                - program_length: Program length in bytes (default: 64 as in paper)
                - max_code_length: Maximum program length (legacy, use program_length)
                - mutation_rate: Mutation rate per instruction (default: 0.01)
                - replication_threshold: Resources needed for replication (default: 1000)
                - symbiosis_benefit: Benefit from symbiotic relationships (default: 0.1)
                - initial_code: Initial programs or None for random
                - use_random_chars: For Brainfuck, use uniform random bytes (0-255) as in paper (default: True)
                - primordial_soup_mode: Use primordial soup interaction model from paper (default: False)
        """
        super().__init__(config)
        self.num_programs = self.config.get('num_programs', 20)
        self.language = self.config.get('language', 'brainfuck').lower()
        self.memory_size = self.config.get('memory_size', 30000)
        # Program length: 64 bytes as in paper, or use max_code_length for backward compatibility
        self.program_length = self.config.get('program_length', 
                                             self.config.get('max_code_length', 64))
        self.mutation_rate = self.config.get('mutation_rate', 0.01)
        self.replication_threshold = self.config.get('replication_threshold', 1000)
        self.symbiosis_benefit = self.config.get('symbiosis_benefit', 0.1)
        self.use_random_chars = self.config.get('use_random_chars', True)  # BFF-style random injection
        self.primordial_soup_mode = self.config.get('primordial_soup_mode', False)
        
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
            # Standard Brainfuck instructions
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
    
    def _get_random_character_set(self) -> List[str]:
        """Get set of random characters for BFF-style random injection (Brainfuck only)
        
        According to the original BFF paper, random characters are injected into seed data,
        allowing evolution to discover which characters are useful. This includes:
        - Standard Brainfuck instructions
        - Printable ASCII characters (for potential evolution beyond standard instructions)
        """
        if self.language == 'brainfuck':
            # Include standard instructions plus printable ASCII
            standard = self._get_instruction_set()
            # Add printable ASCII characters (32-126) excluding control chars
            printable = [chr(i) for i in range(32, 127)]
            # Combine and remove duplicates
            return list(set(standard + printable))
        else:
            return self._get_instruction_set()
    
    def _generate_random_code(self, length: int, use_random_chars: bool = False) -> Any:
        """Generate random code for the current language
        
        Args:
            length: Length of code to generate
            use_random_chars: If True (Brainfuck only), use uniform random bytes (0-255)
                            as described in the original BFF paper (primordial soup)
        """
        if self.language == 'subleq':
            # SUBLEQ programs are sequences of integers (3 per instruction)
            return [random.randint(-10, 100) for _ in range(length * 3)]
        elif self.language in ['z80', '8080']:
            # Machine code bytes
            return bytes([random.randint(0, 255) for _ in range(length)])
        else:
            # String-based languages
            if use_random_chars and self.language == 'brainfuck':
                # BFF paper: uniform distribution over all 256 possible bytes
                # This includes the 10 valid instructions + 246 other bytes
                return bytes([random.randint(0, 255) for _ in range(length)])
            else:
                # Use standard instruction set only
                char_set = self._get_instruction_set()
                return ''.join(random.choices(char_set, k=length))
    
    def initialize(self):
        """Initialize programs"""
        self.programs = []
        initial_code = self.config.get('initial_code', None)
        
        for i in range(self.num_programs):
            if initial_code and i < len(initial_code):
                code = initial_code[i]
            else:
                # Use program_length (64 bytes as in paper for Brainfuck)
                length = self.program_length
                # Use uniform random bytes for Brainfuck (as in original BFF paper)
                use_random = self.use_random_chars and self.language == 'brainfuck'
                code = self._generate_random_code(length, use_random_chars=use_random)
                
                # Convert bytes to string for Brainfuck if needed
                if isinstance(code, bytes) and self.language == 'brainfuck':
                    code = code.decode('latin-1')  # Preserve all 256 byte values
            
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
    
    def _execute_program(self, program: Dict, return_tape: bool = False) -> Tuple[List[int], bool, Optional[List[int]]]:
        """Execute a program and return output
        
        For Brainfuck (BFF), the program modifies itself during execution.
        The modified tape is returned as the new program state.
        
        Args:
            program: Program dictionary with 'code' key
            return_tape: If True, return modified tape (for primordial soup mode)
        
        Returns:
            (output, success, modified_tape)
            modified_tape is None unless return_tape=True and language='brainfuck'
        """
        try:
            modified_tape = None
            if self.language == 'brainfuck':
                # BFF: program modifies itself, no separate output
                output, steps, success, modified_tape = self.interpreter.execute(
                    program['code'],
                    max_steps=8192,  # 2^13 as in paper
                    return_tape=return_tape
                )
            elif self.language == 'forth':
                result = self.interpreter.execute(
                    program['code'],
                    max_steps=1000
                )
                output, steps, success = result
            elif self.language == 'subleq':
                result = self.interpreter.execute(
                    program['code'],
                    max_steps=1000
                )
                output, steps, success = result
            elif self.language in ['z80', '8080']:
                if isinstance(program['code'], str):
                    code_bytes = bytes([ord(c) for c in program['code']])
                elif isinstance(program['code'], list):
                    code_bytes = bytes([b % 256 for b in program['code']])
                else:
                    code_bytes = program['code']
                result = self.interpreter.execute(
                    code_bytes,
                    max_steps=1000
                )
                output, steps, success = result
            else:
                return ([], False, None)
            
            return (output, success, modified_tape)
        except:
            return ([], False, None)
    
    def _calculate_fitness(self, program: Dict) -> float:
        """Calculate fitness based on program behavior
        
        Note: Not used in primordial soup mode (no fitness function in original paper)
        """
        output, success, _ = self._execute_program(program, return_tape=False)
        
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
        """Check if two programs can form symbiotic relationship
        
        Note: Not used in primordial soup mode
        """
        output1, success1, _ = self._execute_program(prog1, return_tape=False)
        output2, success2, _ = self._execute_program(prog2, return_tape=False)
        
        if not (success1 and success2):
            return False
        
        if len(output1) > 0 and len(output2) > 0:
            overlap = len(set(output1) & set(output2))
            total_unique = len(set(output1) | set(output2))
            
            if total_unique > 0:
                complementarity = 1.0 - (overlap / total_unique)
                return complementarity > 0.3
        
        return False
    
    def _primordial_soup_interaction(self, prog1: Dict, prog2: Dict) -> Tuple[Optional[str], Optional[str]]:
        """Primordial soup interaction: combine programs, execute, split
        
        According to the original BFF paper:
        1. Random ordered pairs (A, B) selected
        2. Programs concatenated: AB or BA (random order)
        3. Combined program executed (self-modifies)
        4. Result split back into two 64-byte programs
        
        Args:
            prog1: First program
            prog2: Second program
        
        Returns:
            (new_code1, new_code2) - Modified programs after interaction
            Returns (None, None) if interaction fails
        """
        if self.language != 'brainfuck':
            # Primordial soup mode currently only supported for Brainfuck
            return (None, None)
        
        # Get program codes as strings
        code1 = prog1['code'] if isinstance(prog1['code'], str) else str(prog1['code'])
        code2 = prog2['code'] if isinstance(prog2['code'], str) else str(prog2['code'])
        
        # Random order: AB or BA
        if random.random() < 0.5:
            combined_code = code1 + code2
        else:
            combined_code = code2 + code1
        
        # Execute combined program (it modifies itself)
        temp_program = {'code': combined_code}
        output, success, modified_tape = self._execute_program(temp_program, return_tape=True)
        
        if not success or modified_tape is None:
            return (None, None)
        
        # Convert modified tape back to string (first program_length*2 bytes)
        # The tape contains the modified program
        tape_str = ''.join([chr(b % 256) for b in modified_tape[:self.program_length * 2]])
        
        # Split back into two 64-byte programs
        if len(tape_str) >= self.program_length * 2:
            new_code1 = tape_str[:self.program_length]
            new_code2 = tape_str[self.program_length:self.program_length * 2]
        elif len(tape_str) >= self.program_length:
            # If only one program's worth, split evenly
            mid = len(tape_str) // 2
            new_code1 = tape_str[:mid].ljust(self.program_length, '\x00')
            new_code2 = tape_str[mid:].ljust(self.program_length, '\x00')
        else:
            # Too short - pad with zeros
            new_code1 = (tape_str + '\x00' * self.program_length)[:self.program_length]
            new_code2 = '\x00' * self.program_length
        
        return (new_code1, new_code2)
    
    def step(self):
        """Perform one step of BFF simulation"""
        if self.primordial_soup_mode:
            self._step_primordial_soup()
        else:
            self._step_symbiosis()
    
    def _step_primordial_soup(self):
        """Primordial soup mode: programs combine, execute, and split
        
        According to the original BFF paper:
        - Random ordered pairs (A, B) selected
        - Programs concatenated: AB or BA
        - Combined program executed (self-modifies)
        - Result split back into two 64-byte programs
        - No fitness function - programs just interact
        """
        alive_programs = [p for p in self.programs if p['alive']]
        
        if len(alive_programs) < 2:
            # Need at least 2 programs for interaction
            return
        
        # Number of interactions per step (can be tuned)
        num_interactions = max(1, len(alive_programs) // 10)
        
        for _ in range(num_interactions):
            if len(alive_programs) < 2:
                break
            
            # Random pair selection
            pair = random.sample(alive_programs, 2)
            prog1, prog2 = pair[0], pair[1]
            
            # Primordial soup interaction: combine, execute, split
            new_code1, new_code2 = self._primordial_soup_interaction(prog1, prog2)
            
            if new_code1 is not None and new_code2 is not None:
                # Update programs with modified code
                prog1['code'] = new_code1
                prog2['code'] = new_code2
                prog1['age'] += 1
                prog2['age'] += 1
        
        # Optional background mutations (as mentioned in paper)
        if self.enable_mutations:
            for program in alive_programs:
                if random.random() < self.mutation_rate * len(str(program['code'])):
                    self._mutate_program(program)
        
        # Check for self-replication (autocatalytic reactions)
        # S (replicator) + F (food) → 2·S
        # This happens naturally when a program copies itself during interaction
        # We detect this by checking if programs have replicated patterns
        self._detect_self_replicators()
    
    def _step_symbiosis(self):
        """Symbiosis mode: fitness-based evolution (original implementation)"""
        for program in self.programs:
            if not program['alive']:
                continue
            
            output, success, _ = self._execute_program(program, return_tape=False)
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
        
        # Mutations (only if enabled)
        if self.enable_mutations:
            for program in self.programs:
                if random.random() < self.mutation_rate * len(str(program['code'])):
                    self._mutate_program(program)
    
    def _detect_self_replicators(self):
        """Detect self-replicating programs (autocatalytic reactions)
        
        In primordial soup mode, self-replicators emerge when:
        S (self-replicator) + F (food/other program) → 2·S
        
        This is detected by checking if programs have replicated themselves
        during interactions. For now, this is a placeholder for future
        self-replicator detection logic.
        """
        # TODO: Implement self-replicator detection
        # Check for patterns where a program has copied itself
        # This would indicate autocatalytic reactions
        pass
    
    def apply_mutations(self):
        """Apply mutations: additional mutations beyond those in step()"""
        # Mutations are already handled in step() when enable_mutations is True
        # This method exists for consistency but doesn't add extra mutations
        pass

    def perturb(self, rng) -> bool:
        """Flip a single instruction in one program (for damage spreading).

        BFF state is a population of programs whose code is a string, bytes, or
        list, so the base ndarray perturbation does not apply. We change exactly
        one symbol of one live program to a different value, leaving lengths
        intact.
        """
        candidates = [p for p in self.programs
                      if p.get('alive', True) and p.get('code')]
        if not candidates:
            return False
        prog = candidates[int(rng.randint(len(candidates)))]
        code = prog['code']
        if isinstance(code, str):
            chars = list(code)
            i = int(rng.randint(len(chars)))
            chars[i] = chr((ord(chars[i]) + 1) % 256)
            prog['code'] = ''.join(chars)
            return True
        if isinstance(code, (bytes, bytearray)):
            buf = bytearray(code)
            i = int(rng.randint(len(buf)))
            buf[i] = (buf[i] + 1) % 256
            prog['code'] = bytes(buf)
            return True
        if isinstance(code, list) and code:
            i = int(rng.randint(len(code)))
            if isinstance(code[i], int):
                code[i] = code[i] + 1
                return True
        return False
    
    def _mutate_program(self, program: Dict):
        """Mutate a program's code"""
        if self.language == 'subleq':
            code = program['code'].copy() if isinstance(program['code'], list) else list(program['code'])
            if len(code) == 0:
                return
            mutation_type = random.choice(['insert', 'delete', 'replace'])
            instruction_set = self._get_instruction_set()
            
            if mutation_type == 'insert' and len(code) < self.program_length * 3:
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
            
            if mutation_type == 'insert' and len(code) < self.program_length:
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
            
            if mutation_type == 'insert' and len(code) < self.program_length:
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
        
        # Format code for display
        def format_code(code):
            """Format code for display"""
            if isinstance(code, str):
                return code
            elif isinstance(code, bytes):
                # For binary code, show hex representation
                return ' '.join(f'{b:02x}' for b in code[:50]) + ('...' if len(code) > 50 else '')
            elif isinstance(code, list):
                if all(isinstance(x, int) for x in code):
                    # For integer lists (like SUBLEQ), show as comma-separated
                    return ','.join(str(x) for x in code[:50]) + ('...' if len(code) > 50 else '')
                else:
                    return ''.join(str(x) for x in code)
            else:
                return str(code)
        
        # Get raw byte data for visualization (primordial soup)
        def get_raw_bytes(code):
            """Get raw byte values from code for visualization"""
            if isinstance(code, bytes):
                return list(code)
            elif isinstance(code, str):
                return [ord(c) for c in code]
            elif isinstance(code, list):
                return [int(x) % 256 for x in code]
            else:
                return []
        
        # Collect all program bytes for primordial soup visualization
        all_program_bytes = []
        for p in alive_programs:
            raw_bytes = get_raw_bytes(p['code'])
            all_program_bytes.extend(raw_bytes)
        
        return {
            'language': self.language,
            'programs': [
                {
                    'id': p['id'],
                    'code': format_code(p['code']),
                    'code_raw': p['code'],  # Raw code for character display
                    'raw_bytes': get_raw_bytes(p['code']),  # For visualization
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
            'avg_code_length': np.mean(code_lengths) if code_lengths else 0,
            'all_bytes': all_program_bytes  # For primordial soup visualization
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
