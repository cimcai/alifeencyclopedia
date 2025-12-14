"""Interpreters for various languages in the BFF model"""

from typing import List, Tuple, Optional, Dict, Any, Union
import random


class BrainfuckInterpreter:
    """Extended Brainfuck interpreter for BFF model
    
    Implements the extended Brainfuck variant from:
    "Computational Life: How Well-formed, Self-replicating Programs Emerge from Simple Interaction"
    arXiv:2406.19108
    
    Key differences from standard Brainfuck:
    - Data and instruction tapes are the SAME (self-modifying)
    - Two heads: head0 (data pointer) and head1 (write pointer)
    - No I/O streams - replaced with copy operations between heads
    - Modified instruction set with { } for head1 movement
    """
    
    def __init__(self, memory_size: int = 30000):
        self.memory_size = memory_size
        # BFF instruction set: < > { } - + . , [ ]
        self.instruction_set = ['<', '>', '{', '}', '-', '+', '.', ',', '[', ']']
    
    def execute(self, code: str, max_steps: int = 8192, return_tape: bool = False) -> Tuple[List[int], int, bool, Optional[List[int]]]:
        """
        Execute extended Brainfuck (BFF) code
        
        The code string IS the tape - programs modify themselves during execution.
        Tape is initialized to zero, then code bytes are written to it.
        
        Instruction set:
        - < : head0 = head0 - 1
        - > : head0 = head0 + 1
        - { : head1 = head1 - 1
        - } : head1 = head1 + 1
        - - : tape[head0] = tape[head0] - 1
        - + : tape[head0] = tape[head0] + 1
        - . : tape[head1] = tape[head0] (copy from head0 to head1)
        - , : tape[head0] = tape[head1] (copy from head1 to head0)
        - [ : if (tape[head0] == 0): jump forwards to matching ]
        - ] : if (tape[head0] != 0): jump backwards to matching [
        - Any other character: no-operation (NOP)
        
        Args:
            code: Program code (will be written to tape)
            max_steps: Maximum execution steps (default: 2^13 = 8192 as in paper)
            return_tape: If True, return modified tape (for primordial soup mode)
        
        Returns:
            (output, steps_executed, success, modified_tape)
            Note: output is empty list (no I/O streams in BFF)
            modified_tape is None unless return_tape=True
        """
        # Initialize tape to zero, then write code bytes
        tape = [0] * self.memory_size
        code_bytes = [ord(c) if isinstance(c, str) else c for c in code]
        tape_len = min(len(code_bytes), self.memory_size)
        tape[:tape_len] = code_bytes[:tape_len]
        
        # Two heads as per BFF specification
        head0 = 0  # Data pointer (read/write)
        head1 = 0  # Write pointer (for copy operations)
        ip = 0     # Instruction pointer (starts at 0)
        
        steps = 0
        success = True
        
        # Find matching brackets [ ]
        bracket_pairs = {}
        bracket_stack = []
        for i in range(min(len(tape), self.memory_size)):
            if tape[i] == ord('['):
                bracket_stack.append(i)
            elif tape[i] == ord(']'):
                if not bracket_stack:
                    # Unmatched closing bracket - program terminates
                    success = False
                    break
                start = bracket_stack.pop()
                bracket_pairs[start] = i
                bracket_pairs[i] = start
        
        if bracket_stack:  # Unmatched opening brackets
            success = False
        
        if not success:
            return ([], steps, False)
        
        # Execute program
        while ip >= 0 and ip < self.memory_size and steps < max_steps:
            steps += 1
            instruction = tape[ip]
            
            # Map instruction byte to operation
            if instruction == ord('<'):
                # head0 = head0 - 1
                head0 = (head0 - 1) % self.memory_size
            elif instruction == ord('>'):
                # head0 = head0 + 1
                head0 = (head0 + 1) % self.memory_size
            elif instruction == ord('{'):
                # head1 = head1 - 1
                head1 = (head1 - 1) % self.memory_size
            elif instruction == ord('}'):
                # head1 = head1 + 1
                head1 = (head1 + 1) % self.memory_size
            elif instruction == ord('-'):
                # tape[head0] = tape[head0] - 1
                tape[head0] = (tape[head0] - 1) % 256
            elif instruction == ord('+'):
                # tape[head0] = tape[head0] + 1
                tape[head0] = (tape[head0] + 1) % 256
            elif instruction == ord('.'):
                # tape[head1] = tape[head0] (copy from head0 to head1)
                tape[head1] = tape[head0]
            elif instruction == ord(','):
                # tape[head0] = tape[head1] (copy from head1 to head0)
                tape[head0] = tape[head1]
            elif instruction == ord('['):
                # if (tape[head0] == 0): jump forwards to matching ]
                if tape[head0] == 0:
                    if ip in bracket_pairs:
                        ip = bracket_pairs[ip]
                    else:
                        # No matching bracket - terminate
                        break
            elif instruction == ord(']'):
                # if (tape[head0] != 0): jump backwards to matching [
                if tape[head0] != 0:
                    if ip in bracket_pairs:
                        ip = bracket_pairs[ip]
                    else:
                        # No matching bracket - terminate
                        break
            # Any other byte value is a no-operation (NOP)
            
            ip += 1
        
        # In BFF, there's no output stream - programs modify the tape
        # Return empty output list (as per paper specification)
        modified_tape = tape if return_tape else None
        return ([], steps, success and steps < max_steps, modified_tape)


class ForthInterpreter:
    """Forth interpreter for BFF model"""
    
    def __init__(self, stack_size: int = 1000, memory_size: int = 10000):
        self.stack_size = stack_size
        self.memory_size = memory_size
        # Basic Forth words
        self.words = {
            '+': self._add,
            '-': self._subtract,
            '*': self._multiply,
            '/': self._divide,
            'DUP': self._dup,
            'DROP': self._drop,
            'SWAP': self._swap,
            'OVER': self._over,
            'ROT': self._rot,
            '.': self._dot,
            'EMIT': self._emit,
            '!': self._store,
            '@': self._fetch,
            '>': self._greater,
            '<': self._less,
            '=': self._equal,
            'IF': self._if,
            'THEN': self._then,
            'ELSE': self._else,
            'LOOP': self._loop,
            'DO': self._do,
            'I': self._i,
            'J': self._j,
        }
    
    def execute(self, code: str, max_steps: int = 10000) -> Tuple[List[int], int, bool]:
        """
        Execute Forth code
        
        Returns:
            (output, steps_executed, success)
        """
        stack = []
        memory = [0] * self.memory_size
        here = 0  # Memory pointer
        output = []
        steps = 0
        
        # Tokenize code
        tokens = code.upper().split()
        ip = 0  # Instruction pointer
        condition_stack = []  # For IF/THEN/ELSE
        
        try:
            while ip < len(tokens) and steps < max_steps:
                token = tokens[ip]
                steps += 1
                
                # Check if it's a number
                if token.replace('-', '').isdigit():
                    stack.append(int(token))
                    if len(stack) > self.stack_size:
                        return (output, steps, False)
                
                # Check if it's a word
                elif token in self.words:
                    result = self.words[token](stack, memory, here, output, condition_stack, ip, tokens)
                    if result is False:
                        return (output, steps, False)
                    if isinstance(result, int):
                        ip = result - 1  # -1 because we'll increment
                    here = result if isinstance(result, tuple) else here
                
                # Unknown word - treat as number 0
                else:
                    stack.append(0)
                
                ip += 1
            
            return (output, steps, True)
        except:
            return (output, steps, False)
    
    def _add(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 2:
            return False
        b = stack.pop()
        a = stack.pop()
        stack.append(a + b)
    
    def _subtract(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 2:
            return False
        b = stack.pop()
        a = stack.pop()
        stack.append(a - b)
    
    def _multiply(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 2:
            return False
        b = stack.pop()
        a = stack.pop()
        stack.append(a * b)
    
    def _divide(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 2:
            return False
        b = stack.pop()
        a = stack.pop()
        if b == 0:
            return False
        stack.append(a // b)
    
    def _dup(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 1:
            return False
        stack.append(stack[-1])
    
    def _drop(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 1:
            return False
        stack.pop()
    
    def _swap(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 2:
            return False
        b = stack.pop()
        a = stack.pop()
        stack.append(b)
        stack.append(a)
    
    def _over(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 2:
            return False
        stack.append(stack[-2])
    
    def _rot(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 3:
            return False
        c = stack.pop()
        b = stack.pop()
        a = stack.pop()
        stack.append(b)
        stack.append(c)
        stack.append(a)
    
    def _dot(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 1:
            return False
        output.append(stack.pop())
    
    def _emit(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 1:
            return False
        output.append(stack.pop() % 256)
    
    def _store(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 2:
            return False
        addr = stack.pop()
        val = stack.pop()
        if 0 <= addr < len(memory):
            memory[addr] = val
    
    def _fetch(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 1:
            return False
        addr = stack.pop()
        if 0 <= addr < len(memory):
            stack.append(memory[addr])
        else:
            stack.append(0)
    
    def _greater(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 2:
            return False
        b = stack.pop()
        a = stack.pop()
        stack.append(1 if a > b else 0)
    
    def _less(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 2:
            return False
        b = stack.pop()
        a = stack.pop()
        stack.append(1 if a < b else 0)
    
    def _equal(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 2:
            return False
        b = stack.pop()
        a = stack.pop()
        stack.append(1 if a == b else 0)
    
    def _if(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 1:
            return False
        condition_stack.append(('IF', stack.pop(), ip))
    
    def _then(self, stack, memory, here, output, condition_stack, ip, tokens):
        if not condition_stack or condition_stack[-1][0] != 'IF':
            return False
        condition_stack.pop()
    
    def _else(self, stack, memory, here, output, condition_stack, ip, tokens):
        if not condition_stack or condition_stack[-1][0] != 'IF':
            return False
        _, condition, if_ip = condition_stack.pop()
        if condition == 0:
            # Skip to THEN
            for i in range(ip + 1, len(tokens)):
                if tokens[i] == 'THEN':
                    return i
    
    def _loop(self, stack, memory, here, output, condition_stack, ip, tokens):
        # Simple loop implementation
        pass
    
    def _do(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(stack) < 2:
            return False
        end = stack.pop()
        start = stack.pop()
        condition_stack.append(('DO', start, end, ip))
    
    def _i(self, stack, memory, here, output, condition_stack, ip, tokens):
        if condition_stack and condition_stack[-1][0] == 'DO':
            _, start, end, _ = condition_stack[-1]
            stack.append(start)
    
    def _j(self, stack, memory, here, output, condition_stack, ip, tokens):
        if len(condition_stack) >= 2 and condition_stack[-2][0] == 'DO':
            _, start, end, _ = condition_stack[-2]
            stack.append(start)


class SUBLEQInterpreter:
    """SUBLEQ (Subtract and Branch if Less than or Equal) interpreter"""
    
    def __init__(self, memory_size: int = 10000):
        self.memory_size = memory_size
    
    def execute(self, code: List[int], max_steps: int = 10000) -> Tuple[List[int], int, bool]:
        """
        Execute SUBLEQ code
        
        SUBLEQ instruction: A B C
        Meaning: mem[A] = mem[A] - mem[B]; if mem[A] <= 0, goto C
        
        Returns:
            (output, steps_executed, success)
        """
        memory = code[:self.memory_size] + [0] * (self.memory_size - len(code))
        if len(memory) < self.memory_size:
            memory.extend([0] * (self.memory_size - len(memory)))
        
        pc = 0  # Program counter
        output = []
        steps = 0
        
        try:
            while pc >= 0 and pc < len(memory) - 2 and steps < max_steps:
                steps += 1
                
                # Get instruction (3 operands)
                if pc + 2 >= len(memory):
                    break
                
                a_addr = memory[pc]
                b_addr = memory[pc + 1]
                c_addr = memory[pc + 2]
                
                # Handle special addresses
                # -1 is typically used for input/output
                if a_addr == -1:
                    # Output: print value at b_addr
                    output.append(memory[b_addr] % 256)
                    pc += 3
                elif b_addr == -1:
                    # Input: read into a_addr (we'll use 0 for now)
                    memory[a_addr] = 0
                    pc += 3
                else:
                    # Normal SUBLEQ operation
                    if 0 <= a_addr < len(memory) and 0 <= b_addr < len(memory):
                        memory[a_addr] = memory[a_addr] - memory[b_addr]
                        
                        if memory[a_addr] <= 0:
                            pc = c_addr
                        else:
                            pc += 3
                    else:
                        pc += 3
                
                # Prevent infinite loops
                if pc < 0:
                    break
            
            return (output, steps, True)
        except:
            return (output, steps, False)


class Z80Emulator:
    """Simplified Z80 CPU emulator for BFF model"""
    
    def __init__(self, memory_size: int = 65536):
        self.memory_size = memory_size
        # Z80 registers
        self.registers = {
            'A': 0, 'F': 0, 'B': 0, 'C': 0, 'D': 0, 'E': 0, 'H': 0, 'L': 0,
            'PC': 0, 'SP': 0xFFFF
        }
    
    def execute(self, code: bytes, max_steps: int = 10000) -> Tuple[List[int], int, bool]:
        """
        Execute Z80 code
        
        Returns:
            (output, steps_executed, success)
        """
        memory = list(code) + [0] * (self.memory_size - len(code))
        if len(memory) > self.memory_size:
            memory = memory[:self.memory_size]
        
        output = []
        steps = 0
        
        # Simplified Z80 instruction set
        # Only implement a subset for BFF model
        try:
            while self.registers['PC'] < len(memory) and steps < max_steps:
                steps += 1
                pc = self.registers['PC']
                
                if pc >= len(memory):
                    break
                
                opcode = memory[pc]
                
                # NOP (0x00)
                if opcode == 0x00:
                    self.registers['PC'] += 1
                
                # LD A, n (0x3E)
                elif opcode == 0x3E:
                    if pc + 1 < len(memory):
                        self.registers['A'] = memory[pc + 1]
                        self.registers['PC'] += 2
                    else:
                        break
                
                # LD (HL), A (0x77)
                elif opcode == 0x77:
                    hl = (self.registers['H'] << 8) | self.registers['L']
                    if 0 <= hl < len(memory):
                        memory[hl] = self.registers['A']
                    self.registers['PC'] += 1
                
                # INC A (0x3C)
                elif opcode == 0x3C:
                    self.registers['A'] = (self.registers['A'] + 1) % 256
                    self.registers['PC'] += 1
                
                # DEC A (0x3D)
                elif opcode == 0x3D:
                    self.registers['A'] = (self.registers['A'] - 1) % 256
                    self.registers['PC'] += 1
                
                # ADD A, n (0xC6)
                elif opcode == 0xC6:
                    if pc + 1 < len(memory):
                        self.registers['A'] = (self.registers['A'] + memory[pc + 1]) % 256
                        self.registers['PC'] += 2
                    else:
                        break
                
                # JP nn (0xC3)
                elif opcode == 0xC3:
                    if pc + 2 < len(memory):
                        addr = memory[pc + 1] | (memory[pc + 2] << 8)
                        self.registers['PC'] = addr
                    else:
                        break
                
                # HALT (0x76)
                elif opcode == 0x76:
                    break
                
                # OUT (n), A (0xD3) - output
                elif opcode == 0xD3:
                    output.append(self.registers['A'])
                    self.registers['PC'] += 2
                
                # Default: increment PC
                else:
                    self.registers['PC'] += 1
                    if self.registers['PC'] >= len(memory):
                        break
            
            return (output, steps, True)
        except:
            return (output, steps, False)


class Intel8080Emulator:
    """Simplified Intel 8080 CPU emulator for BFF model"""
    
    def __init__(self, memory_size: int = 65536):
        self.memory_size = memory_size
        # 8080 registers
        self.registers = {
            'A': 0, 'B': 0, 'C': 0, 'D': 0, 'E': 0, 'H': 0, 'L': 0,
            'PC': 0, 'SP': 0xFFFF,
            'flags': {'Z': 0, 'S': 0, 'P': 0, 'CY': 0, 'AC': 0}
        }
    
    def execute(self, code: bytes, max_steps: int = 10000) -> Tuple[List[int], int, bool]:
        """
        Execute 8080 code
        
        Returns:
            (output, steps_executed, success)
        """
        memory = list(code) + [0] * (self.memory_size - len(code))
        if len(memory) > self.memory_size:
            memory = memory[:self.memory_size]
        
        output = []
        steps = 0
        
        # Simplified 8080 instruction set
        try:
            while self.registers['PC'] < len(memory) and steps < max_steps:
                steps += 1
                pc = self.registers['PC']
                
                if pc >= len(memory):
                    break
                
                opcode = memory[pc]
                
                # NOP (0x00)
                if opcode == 0x00:
                    self.registers['PC'] += 1
                
                # MVI A, data (0x3E)
                elif opcode == 0x3E:
                    if pc + 1 < len(memory):
                        self.registers['A'] = memory[pc + 1]
                        self.registers['PC'] += 2
                    else:
                        break
                
                # MOV M, A (0x77) - Move A to memory at HL
                elif opcode == 0x77:
                    hl = (self.registers['H'] << 8) | self.registers['L']
                    if 0 <= hl < len(memory):
                        memory[hl] = self.registers['A']
                    self.registers['PC'] += 1
                
                # INR A (0x3C)
                elif opcode == 0x3C:
                    self.registers['A'] = (self.registers['A'] + 1) % 256
                    self._update_flags(self.registers['A'])
                    self.registers['PC'] += 1
                
                # DCR A (0x3D)
                elif opcode == 0x3D:
                    self.registers['A'] = (self.registers['A'] - 1) % 256
                    self._update_flags(self.registers['A'])
                    self.registers['PC'] += 1
                
                # ADD M (0x86) - Add memory at HL to A
                elif opcode == 0x86:
                    hl = (self.registers['H'] << 8) | self.registers['L']
                    if 0 <= hl < len(memory):
                        result = self.registers['A'] + memory[hl]
                        self.registers['A'] = result % 256
                        self.registers['flags']['CY'] = 1 if result > 255 else 0
                        self._update_flags(self.registers['A'])
                    self.registers['PC'] += 1
                
                # JMP addr (0xC3)
                elif opcode == 0xC3:
                    if pc + 2 < len(memory):
                        addr = memory[pc + 1] | (memory[pc + 2] << 8)
                        self.registers['PC'] = addr
                    else:
                        break
                
                # HLT (0x76)
                elif opcode == 0x76:
                    break
                
                # OUT port (0xD3) - output
                elif opcode == 0xD3:
                    output.append(self.registers['A'])
                    self.registers['PC'] += 2
                
                # Default: increment PC
                else:
                    self.registers['PC'] += 1
                    if self.registers['PC'] >= len(memory):
                        break
            
            return (output, steps, True)
        except:
            return (output, steps, False)
    
    def _update_flags(self, value: int):
        """Update flags register based on value"""
        self.registers['flags']['Z'] = 1 if value == 0 else 0
        self.registers['flags']['S'] = 1 if value & 0x80 else 0
        # Parity (simplified)
        self.registers['flags']['P'] = 1 if bin(value).count('1') % 2 == 0 else 0

