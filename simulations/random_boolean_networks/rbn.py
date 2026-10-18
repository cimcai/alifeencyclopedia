"""Random Boolean Networks (Kauffman NK networks): the canonical graph automaton.

A Random Boolean Network (RBN) is a cellular automaton freed from the lattice:
``N`` binary nodes are wired into a random *directed graph* in which every node
receives ``K`` inputs and updates synchronously according to its own, randomly
assigned Boolean function of those inputs. Introduced by Kauffman (1969) as a
model of gene-regulatory dynamics, the RBN generalizes the fixed-neighbourhood
cellular automaton to an arbitrary graph, and it is the setting in which
Derrida & Pomeau (1986) introduced the annealed approximation to
*damage spreading*. The mean in-degree ``K`` tunes the dynamical regime: ``K<2``
is ordered (perturbations die out), ``K>2`` is chaotic (perturbations spread),
and ``K=2`` sits at the critical order/chaos boundary.

References:
    Kauffman, S. A. (1969). Metabolic stability and epigenesis in randomly
        constructed genetic nets. Journal of Theoretical Biology, 22(3),
        437--467.
    Derrida, B., & Pomeau, Y. (1986). Random networks of automata: a simple
        annealed approximation. Europhysics Letters, 1(2), 45--49.
"""

from typing import Any, Dict, Optional

import numpy as np

from ..base import BaseSimulation


class RandomBooleanNetwork(BaseSimulation):
    """Kauffman NK random Boolean network -- a graph automaton.

    ``N`` binary nodes, each with ``K`` random inputs and a random Boolean
    update function, updated synchronously. The wiring and the per-node truth
    tables are drawn once at initialization and then held fixed; only the node
    states evolve.
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """Initialize a random Boolean network.

        Args:
            config: dictionary with keys:
                - n:       number of nodes (default 256)
                - k:       in-degree, i.e. inputs per node (default 2, critical)
                - bias:    P(truth-table output = 1) (default 0.5)
                - density: initial fraction of nodes set to 1 (default 0.5)
        """
        super().__init__(config)
        self.n = int(self.config.get("n", 256))
        self.k = int(self.config.get("k", 2))
        self.bias = float(self.config.get("bias", 0.5))
        self.density = float(self.config.get("density", 0.5))

        self.inputs: Optional[np.ndarray] = None      # (n, k) source-node indices
        self.functions: Optional[np.ndarray] = None    # (n, 2**k) truth tables
        self.state: Optional[np.ndarray] = None         # (n,) node states

        # Place values that pack a node's K input bits into a truth-table index.
        self._powers = (1 << np.arange(self.k - 1, -1, -1)).astype(np.int64)

        self.initialize()

    def initialize(self):
        """Draw the wiring, the per-node Boolean functions, and initial states.

        Everything is sampled from the *global* NumPy RNG so that external
        seeding (used by the complexity battery for reproducibility) fixes the
        entire network -- topology, functions, and initial condition alike.
        """
        n, k = self.n, self.k
        if k <= n:
            self.inputs = np.array(
                [np.random.choice(n, size=k, replace=False) for _ in range(n)],
                dtype=np.int64,
            )
        else:  # degenerate case K >= N: allow repeated inputs
            self.inputs = np.random.randint(0, n, size=(n, k)).astype(np.int64)
        self.functions = (np.random.random((n, 1 << k)) < self.bias).astype(np.uint8)
        self.state = (np.random.random(n) < self.density).astype(np.uint8)

    def step(self):
        """Synchronously update every node from its K inputs (vectorized)."""
        input_bits = self.state[self.inputs]              # (n, k)
        idx = input_bits.astype(np.int64) @ self._powers  # (n,) truth-table index
        self.state = self.functions[np.arange(self.n), idx]

    def get_state(self) -> np.ndarray:
        """Return the current node-state vector."""
        return self.state.copy()

    def get_state_entropy(self) -> float:
        """Binary Shannon entropy of the node states (bits)."""
        p1 = float(np.mean(self.state))
        p0 = 1.0 - p1
        if p1 <= 0.0 or p1 >= 1.0:
            return 0.0
        return float(-p1 * np.log2(p1) - p0 * np.log2(p0))

    def perturb(self, rng: np.random.RandomState) -> bool:
        """Flip a single *node state* bit for damage-spreading analyses.

        Overrides the base implementation, which would perturb the largest
        ndarray attribute (here the truth-table matrix) and thereby damage the
        network's *rule* rather than its *state*. Damage spreading must compare
        two identical networks whose states differ by exactly one node.
        """
        if self.state is None or self.state.size == 0:
            return False
        idx = int(rng.randint(self.state.size))
        self.state[idx] ^= 1
        return True

    def apply_mutations(self):
        """Optionally flip node states with probability ``mutation_rate``."""
        if not self.enable_mutations or self.mutation_rate <= 0:
            return
        flips = np.random.random(self.n) < self.mutation_rate
        self.state[flips] ^= 1
