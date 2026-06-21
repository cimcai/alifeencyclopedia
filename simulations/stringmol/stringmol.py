"""Stringmol - String rewriting system for molecular evolution"""

import numpy as np
import random
from ..base import BaseSimulation
from typing import Dict, Any, Optional, List, Tuple


class Stringmol(BaseSimulation):
    """Stringmol - String rewriting system simulating molecular evolution"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Stringmol simulation
        
        Args:
            config: Configuration dictionary with keys:
                - alphabet: Available symbols (default: ['A', 'B', 'C', 'D'])
                - initial_strings: List of initial strings or None for random
                - num_strings: Number of strings in population (default: 20)
                - max_length: Maximum string length (default: 50)
                - mutation_rate: Probability of mutation per symbol (default: 0.01)
                - reaction_rate: Probability of reaction per step (default: 0.1)
                - catalysis_prob: Probability of catalysis (default: 0.3)
        """
        super().__init__(config)
        self.alphabet = self.config.get('alphabet', ['A', 'B', 'C', 'D'])
        self.num_strings = self.config.get('num_strings', 20)
        self.max_length = self.config.get('max_length', 50)
        self.mutation_rate = self.config.get('mutation_rate', 0.01)
        self.reaction_rate = self.config.get('reaction_rate', 0.1)
        self.catalysis_prob = self.config.get('catalysis_prob', 0.3)
        
        self.strings = []  # List of strings (each is a list of symbols)
        self.reaction_rules = {}  # Dictionary of reaction rules
        
        self.initialize()
    
    def initialize(self):
        """Initialize string population"""
        if 'initial_strings' in self.config:
            self.strings = [list(s) for s in self.config['initial_strings']]
        else:
            # Random initialization
            for _ in range(self.num_strings):
                length = random.randint(5, self.max_length // 2)
                string = [random.choice(self.alphabet) for _ in range(length)]
                self.strings.append(string)
        
        # Initialize reaction rules (P-system rules)
        self._initialize_reaction_rules()
    
    def _initialize_reaction_rules(self):
        """Initialize reaction rules (string rewriting rules)"""
        # Create random reaction rules: pattern -> product
        # Simplified: reactions are of form XY -> ZW
        for i in range(10):  # 10 random rules
            pattern = random.choice(self.alphabet) + random.choice(self.alphabet)
            product = random.choice(self.alphabet) + random.choice(self.alphabet)
            self.reaction_rules[pattern] = product
    
    def _find_reactions(self, string: List[str]) -> List[Tuple[int, str, str]]:
        """
        Find possible reactions in a string
        
        Returns:
            List of (position, pattern, product) tuples
        """
        reactions = []
        for i in range(len(string) - 1):
            pattern = ''.join(string[i:i+2])
            if pattern in self.reaction_rules:
                reactions.append((i, pattern, self.reaction_rules[pattern]))
        return reactions
    
    def _apply_reaction(self, string: List[str], pos: int, product: str) -> List[str]:
        """Apply a reaction to a string"""
        new_string = string.copy()
        new_string[pos:pos+2] = list(product)
        return new_string
    
    def step(self):
        """Perform one step of Stringmol simulation"""
        new_strings = []
        
        for string in self.strings:
            # Mutations (only if enabled)
            mutated_string = string.copy()
            if self.enable_mutations:
                for i in range(len(mutated_string)):
                    if random.random() < self.mutation_rate:
                        mutated_string[i] = random.choice(self.alphabet)
            
            # Reactions
            if random.random() < self.reaction_rate:
                reactions = self._find_reactions(mutated_string)
                if reactions:
                    pos, pattern, product = random.choice(reactions)
                    mutated_string = self._apply_reaction(mutated_string, pos, product)
            
            # Catalysis (one string catalyzes reaction in another)
            if random.random() < self.catalysis_prob and len(self.strings) > 1:
                catalyst = random.choice(self.strings)
                if catalyst != string:
                    # Catalyst increases reaction probability
                    reactions = self._find_reactions(mutated_string)
                    if reactions:
                        pos, pattern, product = random.choice(reactions)
                        mutated_string = self._apply_reaction(mutated_string, pos, product)
            
            # Length constraint
            if len(mutated_string) > self.max_length:
                mutated_string = mutated_string[:self.max_length]
            elif len(mutated_string) == 0:
                # Reinitialize if string disappears
                mutated_string = [random.choice(self.alphabet) for _ in range(5)]
            
            new_strings.append(mutated_string)
        
        # Replication (strings with certain patterns replicate)
        additional_strings = []
        for string in new_strings:
            if random.random() < 0.05:  # Replication probability
                # Check for replication pattern (e.g., contains 'AA')
                if any(''.join(string[i:i+2]) == 'AA' for i in range(len(string)-1)):
                    additional_strings.append(string.copy())
        
        self.strings = new_strings + additional_strings
        
        # Limit population size
        if len(self.strings) > self.num_strings * 2:
            self.strings = random.sample(self.strings, self.num_strings)
    
    def perturb(self, rng) -> bool:
        """Flip a single symbol in one string (for damage spreading).

        Stringmol state is a population of symbol lists, so the base ndarray
        perturbation does not apply. We change one symbol of one string to a
        different alphabet symbol, leaving lengths intact.
        """
        candidates = [s for s in self.strings if s]
        if not candidates:
            return False
        string = candidates[int(rng.randint(len(candidates)))]
        i = int(rng.randint(len(string)))
        alternatives = [a for a in self.alphabet if a != string[i]]
        if not alternatives:
            return False
        string[i] = alternatives[int(rng.randint(len(alternatives)))]
        return True

    def get_state(self) -> Dict[str, Any]:
        """Get current simulation state"""
        return {
            'strings': [''.join(s) for s in self.strings],
            'num_strings': len(self.strings),
            'avg_length': np.mean([len(s) for s in self.strings]) if self.strings else 0,
            'reaction_rules': self.reaction_rules.copy()
        }
    
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of string population"""
        if not self.strings:
            return 0.0
        
        # Calculate entropy of symbol distribution
        all_symbols = []
        for string in self.strings:
            all_symbols.extend(string)
        
        if not all_symbols:
            return 0.0
        
        unique, counts = np.unique(all_symbols, return_counts=True)
        probs = counts / len(all_symbols)
        
        entropy = -np.sum(probs * np.log2(probs + 1e-10))
        return entropy

