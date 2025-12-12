"""Genetic Algorithm framework"""

import numpy as np
import random
from ..base import BaseSimulation
from typing import Dict, Any, Optional, Callable, List, Tuple


class GeneticAlgorithm(BaseSimulation):
    """Genetic Algorithm/Evolutionary System framework"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize Genetic Algorithm
        
        Args:
            config: Configuration dictionary with keys:
                - population_size: Number of individuals (default: 50)
                - genome_length: Length of genome (default: 20)
                - fitness_function: Function to evaluate fitness (default: sum of genome)
                - mutation_rate: Probability of mutation per gene (default: 0.01)
                - crossover_rate: Probability of crossover (default: 0.7)
                - selection_method: 'tournament', 'roulette', 'rank' (default: 'tournament')
                - tournament_size: Size of tournament for selection (default: 3)
                - elitism: Number of best individuals to keep (default: 2)
                - genome_type: 'binary', 'real', 'permutation' (default: 'binary')
        """
        super().__init__(config)
        self.population_size = self.config.get('population_size', 50)
        self.genome_length = self.config.get('genome_length', 20)
        self.mutation_rate = self.config.get('mutation_rate', 0.01)
        self.crossover_rate = self.config.get('crossover_rate', 0.7)
        self.selection_method = self.config.get('selection_method', 'tournament')
        self.tournament_size = self.config.get('tournament_size', 3)
        self.elitism = self.config.get('elitism', 2)
        self.genome_type = self.config.get('genome_type', 'binary')
        
        # Fitness function
        self.fitness_function = self.config.get('fitness_function', self._default_fitness)
        
        # Population: list of genomes
        self.population = None
        self.fitness_scores = None
        self.generation = 0
        
        self.initialize()
    
    def _default_fitness(self, genome: np.ndarray) -> float:
        """Default fitness function: sum of genome values"""
        return float(np.sum(genome))
    
    def initialize(self):
        """Initialize population"""
        if self.genome_type == 'binary':
            self.population = np.random.randint(0, 2, size=(self.population_size, self.genome_length))
        elif self.genome_type == 'real':
            self.population = np.random.random((self.population_size, self.genome_length))
        elif self.genome_type == 'permutation':
            # Permutation genomes (e.g., for TSP)
            base = np.arange(self.genome_length)
            self.population = np.array([np.random.permutation(base) for _ in range(self.population_size)])
        else:
            raise ValueError(f"Unknown genome type: {self.genome_type}")
        
        self.fitness_scores = np.array([self.fitness_function(genome) for genome in self.population])
        self.generation = 0
    
    def step(self):
        """Perform one generation of evolution"""
        # Selection
        parents = self._select_parents()
        
        # Crossover and mutation
        offspring = []
        for i in range(0, len(parents) - 1, 2):
            if random.random() < self.crossover_rate:
                child1, child2 = self._crossover(parents[i], parents[i+1])
            else:
                child1, child2 = parents[i].copy(), parents[i+1].copy()
            
            child1 = self._mutate(child1)
            child2 = self._mutate(child2)
            offspring.extend([child1, child2])
        
        # Elitism: keep best individuals
        if self.elitism > 0:
            elite_indices = np.argsort(self.fitness_scores)[-self.elitism:]
            elite = [self.population[i].copy() for i in elite_indices]
            # Replace worst offspring with elite
            offspring = elite + offspring[:-self.elitism]
        
        # Update population
        self.population = np.array(offspring[:self.population_size])
        self.fitness_scores = np.array([self.fitness_function(genome) for genome in self.population])
        self.generation += 1
    
    def apply_mutations(self):
        """Apply additional mutations: randomly modify genomes with probability mutation_rate"""
        if not self.enable_mutations or self.mutation_rate <= 0:
            return
        
        # Apply random mutations to random individuals
        num_mutations = int(self.population_size * self.mutation_rate)
        if num_mutations > 0:
            indices = np.random.choice(self.population_size, size=num_mutations, replace=False)
            for idx in indices:
                # Randomly modify a gene
                gene_idx = np.random.randint(0, self.genome_length)
                if self.genome_type == 'binary':
                    self.population[idx, gene_idx] = 1 - self.population[idx, gene_idx]
                elif self.genome_type == 'real':
                    self.population[idx, gene_idx] = np.random.random()
                elif self.genome_type == 'permutation':
                    # Swap two random positions
                    pos2 = np.random.randint(0, self.genome_length)
                    self.population[idx, gene_idx], self.population[idx, pos2] = \
                        self.population[idx, pos2], self.population[idx, gene_idx]
            
            # Recalculate fitness for mutated individuals
            for idx in indices:
                self.fitness_scores[idx] = self.fitness_function(self.population[idx])
    
    def _select_parents(self) -> List[np.ndarray]:
        """Select parents based on selection method"""
        if self.selection_method == 'tournament':
            return self._tournament_selection()
        elif self.selection_method == 'roulette':
            return self._roulette_selection()
        elif self.selection_method == 'rank':
            return self._rank_selection()
        else:
            raise ValueError(f"Unknown selection method: {self.selection_method}")
    
    def _tournament_selection(self) -> List[np.ndarray]:
        """Tournament selection"""
        parents = []
        for _ in range(self.population_size):
            tournament_indices = np.random.choice(self.population_size, self.tournament_size, replace=False)
            tournament_fitness = self.fitness_scores[tournament_indices]
            winner_idx = tournament_indices[np.argmax(tournament_fitness)]
            parents.append(self.population[winner_idx].copy())
        return parents
    
    def _roulette_selection(self) -> List[np.ndarray]:
        """Roulette wheel selection"""
        # Normalize fitness to probabilities
        min_fitness = np.min(self.fitness_scores)
        adjusted_fitness = self.fitness_scores - min_fitness + 1e-6  # Avoid zeros
        probabilities = adjusted_fitness / np.sum(adjusted_fitness)
        
        parents = []
        for _ in range(self.population_size):
            idx = np.random.choice(self.population_size, p=probabilities)
            parents.append(self.population[idx].copy())
        return parents
    
    def _rank_selection(self) -> List[np.ndarray]:
        """Rank-based selection"""
        ranks = np.argsort(np.argsort(self.fitness_scores)) + 1
        probabilities = ranks / np.sum(ranks)
        
        parents = []
        for _ in range(self.population_size):
            idx = np.random.choice(self.population_size, p=probabilities)
            parents.append(self.population[idx].copy())
        return parents
    
    def _crossover(self, parent1: np.ndarray, parent2: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Perform crossover between two parents"""
        if self.genome_type == 'permutation':
            # Order crossover for permutations
            return self._order_crossover(parent1, parent2)
        else:
            # Single-point crossover
            point = random.randint(1, len(parent1) - 1)
            child1 = np.concatenate([parent1[:point], parent2[point:]])
            child2 = np.concatenate([parent2[:point], parent1[point:]])
            return child1, child2
    
    def _order_crossover(self, parent1: np.ndarray, parent2: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Order crossover for permutation genomes"""
        point1 = random.randint(0, len(parent1) - 1)
        point2 = random.randint(point1, len(parent1))
        
        # Create children
        child1 = np.full_like(parent1, -1)
        child2 = np.full_like(parent2, -1)
        
        # Copy segment
        child1[point1:point2] = parent1[point1:point2]
        child2[point1:point2] = parent2[point1:point2]
        
        # Fill remaining positions
        self._fill_permutation(child1, parent2, point1, point2)
        self._fill_permutation(child2, parent1, point1, point2)
        
        return child1, child2
    
    def _fill_permutation(self, child: np.ndarray, parent: np.ndarray, start: int, end: int):
        """Fill permutation child with remaining values from parent"""
        used = set(child[start:end])
        parent_values = [v for v in parent if v not in used]
        
        idx = 0
        for i in range(len(child)):
            if child[i] == -1:
                child[i] = parent_values[idx]
                idx += 1
    
    def _mutate(self, genome: np.ndarray) -> np.ndarray:
        """Mutate genome"""
        mutated = genome.copy()
        
        if self.genome_type == 'binary':
            mask = np.random.random(len(genome)) < self.mutation_rate
            mutated[mask] = 1 - mutated[mask]
        elif self.genome_type == 'real':
            mask = np.random.random(len(genome)) < self.mutation_rate
            mutated[mask] += np.random.normal(0, 0.1, np.sum(mask))
            mutated = np.clip(mutated, 0, 1)
        elif self.genome_type == 'permutation':
            if random.random() < self.mutation_rate:
                # Swap two random positions
                i, j = random.sample(range(len(genome)), 2)
                mutated[i], mutated[j] = mutated[j], mutated[i]
        
        return mutated
    
    def get_state(self) -> Dict[str, Any]:
        """Get current simulation state"""
        return {
            'population': self.population.copy(),
            'fitness_scores': self.fitness_scores.copy(),
            'generation': self.generation,
            'best_fitness': np.max(self.fitness_scores),
            'avg_fitness': np.mean(self.fitness_scores)
        }
    
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of population diversity"""
        # Calculate entropy of population distribution
        if self.genome_type == 'binary':
            # Entropy of bit distribution across population
            bit_probs = np.mean(self.population, axis=0)
            entropy = -np.sum(bit_probs * np.log2(bit_probs + 1e-10) + 
                            (1 - bit_probs) * np.log2(1 - bit_probs + 1e-10))
        else:
            # Entropy of fitness distribution
            hist, _ = np.histogram(self.fitness_scores, bins=20)
            hist = hist[hist > 0]
            probs = hist / hist.sum()
            entropy = -np.sum(probs * np.log2(probs + 1e-10))
        
        return entropy
    
    def get_best_individual(self) -> Tuple[np.ndarray, float]:
        """Get best individual and its fitness"""
        best_idx = np.argmax(self.fitness_scores)
        return self.population[best_idx].copy(), self.fitness_scores[best_idx]

