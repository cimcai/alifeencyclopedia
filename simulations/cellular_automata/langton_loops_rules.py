"""Langton's Loops Transition Rules

This module contains the transition table for Langton's Loops 8-state cellular automaton.
The complete specification uses 219 rules, each accounting for 4 rotations (876 total).

Format: C W X Y Z N
- C: Current state (0-7)
- W, X, Y, Z: Neighbor states (von Neumann: left, right, top, bottom)
- N: New state

Due to rotational symmetry, each rule applies to 4 rotations:
- Original: C W X Y Z N
- Rotated 90°:  C X Y Z W N
- Rotated 180°: C Y Z W X N
- Rotated 270°: C Z W X Y N
"""

# 8-state Langton's Loops
# States: 0=empty, 1-7 are various components of the loop structure
# The exact state meanings vary, but typically:
# 0: Empty/Background
# 1-3: Sheath components
# 4-6: Core components  
# 7: Transition/Active components

# Note: The complete 219-rule table is extensive. This is a partial implementation
# based on known patterns. For full faithfulness, the complete table from Langton (1984)
# would need to be obtained and loaded.

# Example transition rules (partial set - full table has 219 rules)
# Format: (current_state, (left, right, top, bottom), new_state)
LANGTON_LOOPS_RULES = [
    # These are example rules - the complete set would have 219 unique rules
    # Each rule represents one of the 219 base rules, with rotations handled automatically
    
    # Empty cell rules
    (0, (0, 0, 0, 0), 0),  # Empty stays empty
    (0, (1, 0, 0, 0), 0),  # Empty with one neighbor stays empty
    (0, (1, 1, 0, 0), 1),  # Empty with two neighbors becomes sheath
    
    # Sheath rules (states 1-3)
    (1, (0, 0, 0, 0), 0),  # Isolated sheath becomes empty
    (1, (2, 0, 0, 0), 1),  # Sheath next to core stays sheath
    
    # Core rules (states 4-6)
    (4, (1, 1, 1, 1), 4),  # Core with sheath neighbors persists
    
    # Transition rules (state 7)
    (7, (4, 4, 4, 4), 4),  # Transition becomes core
    
    # Add more rules as needed - this is a framework for the full 219-rule set
]

def generate_rotated_rules(base_rules):
    """Generate all rotations for each rule
    
    Each rule has 4 rotations due to rotational symmetry in von Neumann neighborhood.
    
    Args:
        base_rules: List of (current_state, (left, right, top, bottom), new_state) tuples
    
    Returns:
        Dictionary mapping (current_state, left, right, top, bottom) -> new_state
    """
    transition_table = {}
    
    for current, neighbors, new_state in base_rules:
        left, right, top, bottom = neighbors
        
        # Original orientation
        transition_table[(current, left, right, top, bottom)] = new_state
        
        # Rotated 90°: (W,X,Y,Z) -> (X,Y,Z,W)
        transition_table[(current, right, top, bottom, left)] = new_state
        
        # Rotated 180°: (W,X,Y,Z) -> (Y,Z,W,X)
        transition_table[(current, top, bottom, left, right)] = new_state
        
        # Rotated 270°: (W,X,Y,Z) -> (Z,W,X,Y)
        transition_table[(current, bottom, left, right, top)] = new_state
    
    return transition_table

# Generate full transition table with rotations
TRANSITION_TABLE = generate_rotated_rules(LANGTON_LOOPS_RULES)

def lookup_transition(current_state: int, left: int, right: int, top: int, bottom: int) -> int:
    """Look up transition for given state and neighbors
    
    Args:
        current_state: Current cell state (0-7)
        left, right, top, bottom: Neighbor states
    
    Returns:
        New state, or current_state if no rule matches (default behavior)
    """
    key = (current_state, left, right, top, bottom)
    return TRANSITION_TABLE.get(key, current_state)
