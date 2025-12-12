"""BFF (Best Friend Forever) - Computational Symbiosis Model"""

import numpy as np
from ..base import BaseSimulation
from typing import Dict, Any, Optional, List, Tuple


class BFFSymbiosis(BaseSimulation):
    """BFF Computational Symbiosis - mutualistic computational relationships"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        Initialize BFF Symbiosis simulation
        
        Args:
            config: Configuration dictionary with keys:
                - num_agents: Number of computational agents (default: 20)
                - world_size: Size of world (default: 100)
                - resource_abundance: Base resource level (default: 1.0)
                - cooperation_strength: Strength of mutualistic benefits (default: 0.1)
                - competition_strength: Strength of competition (default: 0.05)
                - mutation_rate: Rate of trait mutation (default: 0.01)
                - initial_traits: Initial trait values or None for random
        """
        super().__init__(config)
        self.num_agents = self.config.get('num_agents', 20)
        self.world_size = self.config.get('world_size', 100)
        self.resource_abundance = self.config.get('resource_abundance', 1.0)
        self.cooperation_strength = self.config.get('cooperation_strength', 0.1)
        self.competition_strength = self.config.get('competition_strength', 0.05)
        self.mutation_rate = self.config.get('mutation_rate', 0.01)
        
        # Agents: each has position, traits, resources, and partnerships
        self.agents = None
        self.resources = None
        
        self.initialize()
    
    def initialize(self):
        """Initialize agents and resources"""
        # Initialize resources in world
        self.resources = np.random.exponential(self.resource_abundance, 
                                               size=(self.world_size, self.world_size))
        
        # Initialize agents
        self.agents = []
        initial_traits = self.config.get('initial_traits', None)
        
        for i in range(self.num_agents):
            x = np.random.randint(0, self.world_size)
            y = np.random.randint(0, self.world_size)
            
            if initial_traits is not None:
                traits = initial_traits[i].copy() if i < len(initial_traits) else np.random.random(3)
            else:
                # Traits: [specialization, cooperation_tendency, efficiency]
                traits = np.random.random(3)
            
            agent = {
                'id': i,
                'position': np.array([x, y], dtype=float),
                'traits': traits,
                'resources': 100.0,
                'partners': [],  # List of agent IDs
                'age': 0,
                'alive': True
            }
            self.agents.append(agent)
    
    def step(self):
        """Perform one step of BFF symbiosis simulation"""
        # Update resources (regeneration)
        self.resources += np.random.exponential(self.resource_abundance * 0.1, 
                                                size=self.resources.shape)
        
        # Agent interactions
        for agent in self.agents:
            if not agent['alive']:
                continue
            
            # Collect resources
            x, y = int(agent['position'][0]), int(agent['position'][1])
            x = np.clip(x, 0, self.world_size - 1)
            y = np.clip(y, 0, self.world_size - 1)
            
            collected = self.resources[x, y] * agent['traits'][2]  # Efficiency trait
            agent['resources'] += collected
            self.resources[x, y] *= 0.5  # Deplete resource
            
            # Find potential partners (nearby agents)
            nearby_agents = self._find_nearby_agents(agent, radius=10)
            
            # Form partnerships based on complementarity
            for other_agent in nearby_agents:
                complementarity = self._calculate_complementarity(agent, other_agent)
                
                if complementarity > 0.5 and agent['id'] not in other_agent['partners']:
                    # Form partnership
                    agent['partners'].append(other_agent['id'])
                    other_agent['partners'].append(agent['id'])
                
                # Mutualistic benefits
                if other_agent['id'] in agent['partners']:
                    benefit = self.cooperation_strength * complementarity
                    agent['resources'] += benefit * agent['traits'][1]  # Cooperation trait
                    other_agent['resources'] += benefit * other_agent['traits'][1]
            
            # Competition with non-partners
            for other_agent in nearby_agents:
                if other_agent['id'] not in agent['partners']:
                    competition_cost = self.competition_strength * (1 - complementarity)
                    agent['resources'] -= competition_cost
                    other_agent['resources'] -= competition_cost
            
            # Resource consumption
            agent['resources'] -= 1.0  # Base consumption
            agent['age'] += 1
            
            # Death
            if agent['resources'] <= 0:
                agent['alive'] = False
                # Break partnerships
                for partner_id in agent['partners']:
                    partner = self.agents[partner_id]
                    if agent['id'] in partner['partners']:
                        partner['partners'].remove(agent['id'])
                agent['partners'] = []
            
            # Reproduction (if resources sufficient)
            if agent['resources'] > 200 and np.random.random() < 0.01:
                self._reproduce_agent(agent)
            
            # Movement (random walk with slight bias toward resources)
            self._move_agent(agent)
        
        # Remove dead agents
        self.agents = [a for a in self.agents if a['alive']]
        
        # Mutations
        for agent in self.agents:
            if np.random.random() < self.mutation_rate:
                agent['traits'] += np.random.normal(0, 0.05, size=3)
                agent['traits'] = np.clip(agent['traits'], 0, 1)
    
    def _find_nearby_agents(self, agent: Dict, radius: float) -> List[Dict]:
        """Find agents within radius"""
        nearby = []
        for other in self.agents:
            if other['id'] == agent['id'] or not other['alive']:
                continue
            
            distance = np.linalg.norm(agent['position'] - other['position'])
            if distance < radius:
                nearby.append(other)
        return nearby
    
    def _calculate_complementarity(self, agent1: Dict, agent2: Dict) -> float:
        """Calculate complementarity between two agents"""
        # Complementarity based on trait differences
        trait_diff = np.abs(agent1['traits'] - agent2['traits'])
        # High complementarity when traits are different (specialization)
        complementarity = np.mean(trait_diff)
        return complementarity
    
    def _move_agent(self, agent: Dict):
        """Move agent (random walk with resource bias)"""
        # Random movement
        movement = np.random.normal(0, 1, size=2)
        
        # Bias toward higher resources
        x, y = int(agent['position'][0]), int(agent['position'][1])
        if x < self.world_size - 1 and y < self.world_size - 1:
            grad_x = self.resources[min(x+1, self.world_size-1), y] - self.resources[max(x-1, 0), y]
            grad_y = self.resources[x, min(y+1, self.world_size-1)] - self.resources[x, max(y-1, 0)]
            gradient = np.array([grad_x, grad_y])
            gradient = gradient / (np.linalg.norm(gradient) + 1e-6)
            movement += gradient * 0.5
        
        agent['position'] += movement
        agent['position'] = np.clip(agent['position'], 0, self.world_size - 1)
    
    def _reproduce_agent(self, parent: Dict):
        """Reproduce agent"""
        # Find partner for reproduction
        if not parent['partners']:
            return
        
        partner_id = np.random.choice(parent['partners'])
        partner = self.agents[partner_id]
        
        # Create offspring
        x, y = int(parent['position'][0]), int(parent['position'][1])
        new_traits = (parent['traits'] + partner['traits']) / 2  # Average traits
        
        # Mutation
        if np.random.random() < self.mutation_rate:
            new_traits += np.random.normal(0, 0.1, size=3)
            new_traits = np.clip(new_traits, 0, 1)
        
        new_agent = {
            'id': len(self.agents),
            'position': np.array([x, y], dtype=float) + np.random.normal(0, 2, size=2),
            'traits': new_traits,
            'resources': 50.0,
            'partners': [],
            'age': 0,
            'alive': True
        }
        
        new_agent['position'] = np.clip(new_agent['position'], 0, self.world_size - 1)
        
        self.agents.append(new_agent)
        parent['resources'] -= 100
        partner['resources'] -= 100
    
    def get_state(self) -> Dict[str, Any]:
        """Get current simulation state"""
        return {
            'agents': [a.copy() for a in self.agents if a['alive']],
            'resources': self.resources.copy(),
            'num_agents': len([a for a in self.agents if a['alive']]),
            'avg_resources': np.mean([a['resources'] for a in self.agents if a['alive']]) if self.agents else 0,
            'num_partnerships': sum(len(a['partners']) for a in self.agents if a['alive']) // 2
        }
    
    def get_state_entropy(self) -> float:
        """Calculate Shannon entropy of system state"""
        # Calculate entropy of resource distribution
        resource_flat = self.resources.flatten()
        hist, _ = np.histogram(resource_flat, bins=50)
        hist = hist[hist > 0]
        probs = hist / hist.sum()
        
        entropy = -np.sum(probs * np.log2(probs + 1e-10))
        return entropy

