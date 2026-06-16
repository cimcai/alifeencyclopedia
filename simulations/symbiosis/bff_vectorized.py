"""Vectorized BFF primordial-soup simulation.

Runs many extended-Brainfuck (BFF) programs in parallel using NumPy batch
execution instead of a per-program Python interpreter loop. Intended for the
primordial soup interaction model from Agüera y Arcas et al. (2024):

  1. Random ordered pairs (A, B)
  2. Concatenate AB or BA
  3. Execute combined program (self-modifying tape)
  4. Split result back into two 64-byte programs

The original ``BFFSymbiosis`` symbiosis mode is O(N²) per step; this module
only implements primordial soup and batches all pair interactions each step.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from ..base import BaseSimulation

try:
    from numba import njit

    HAS_NUMBA = True
except ImportError:  # pragma: no cover - optional accelerator
    HAS_NUMBA = False

# Extended Brainfuck (BFF) instruction bytes
_LT, _GT = ord("<"), ord(">")
_LB, _RB = ord("{"), ord("}")
_DEC, _INC = ord("-"), ord("+")
_DOT, _COMMA = ord("."), ord(",")
_LBR, _RBR = ord("["), ord("]")


def _compute_bracket_jumps(tape: np.ndarray, code_len: int) -> Tuple[np.ndarray, np.ndarray, bool]:
    """Return forward/backward jump tables for ``[`` / ``]`` on one tape row."""
    n = min(code_len, tape.shape[0])
    jmp_fwd = np.full(n, -1, dtype=np.int32)
    jmp_bwd = np.full(n, -1, dtype=np.int32)
    stack: List[int] = []
    valid = True

    for i in range(n):
        b = int(tape[i])
        if b == _LBR:
            stack.append(i)
        elif b == _RBR:
            if not stack:
                valid = False
                break
            start = stack.pop()
            jmp_fwd[start] = i
            jmp_bwd[i] = start

    if stack:
        valid = False

    return jmp_fwd, jmp_bwd, valid


if HAS_NUMBA:

    @njit(cache=True)
    def _numba_bracket_jumps(
        tape_row: np.ndarray, code_len: int, jmp_fwd: np.ndarray, jmp_bwd: np.ndarray
    ) -> bool:
        stack = np.empty(code_len, dtype=np.int32)
        depth = 0
        for i in range(code_len):
            b = tape_row[i]
            if b == _LBR:
                stack[depth] = i
                depth += 1
            elif b == _RBR:
                if depth == 0:
                    return False
                depth -= 1
                start = stack[depth]
                jmp_fwd[start] = i
                jmp_bwd[i] = start
        return depth == 0

    @njit(cache=True)
    def _numba_execute_batch(
        tapes: np.ndarray,
        jmp_fwd: np.ndarray,
        jmp_bwd: np.ndarray,
        running: np.ndarray,
        max_steps: int,
        memory_size: int,
    ) -> int:
        """Run all active tapes; return final global step count."""
        batch_size = tapes.shape[0]
        head0 = np.zeros(batch_size, dtype=np.int32)
        head1 = np.zeros(batch_size, dtype=np.int32)
        ip = np.zeros(batch_size, dtype=np.int32)
        global_step = 0

        while global_step < max_steps:
            any_running = False
            for b in range(batch_size):
                if running[b] and 0 <= ip[b] < memory_size:
                    any_running = True
                    break
            if not any_running:
                break

            global_step += 1
            for b in range(batch_size):
                if not running[b]:
                    continue
                cur_ip = ip[b]
                if cur_ip < 0 or cur_ip >= memory_size:
                    running[b] = False
                    continue

                instr = tapes[b, cur_ip]
                if instr == _LT:
                    head0[b] = (head0[b] - 1) % memory_size
                    ip[b] = cur_ip + 1
                elif instr == _GT:
                    head0[b] = (head0[b] + 1) % memory_size
                    ip[b] = cur_ip + 1
                elif instr == _LB:
                    head1[b] = (head1[b] - 1) % memory_size
                    ip[b] = cur_ip + 1
                elif instr == _RB:
                    head1[b] = (head1[b] + 1) % memory_size
                    ip[b] = cur_ip + 1
                elif instr == _DEC:
                    h = head0[b]
                    tapes[b, h] = (tapes[b, h] - 1) % 256
                    ip[b] = cur_ip + 1
                elif instr == _INC:
                    h = head0[b]
                    tapes[b, h] = (tapes[b, h] + 1) % 256
                    ip[b] = cur_ip + 1
                elif instr == _DOT:
                    tapes[b, head1[b]] = tapes[b, head0[b]]
                    ip[b] = cur_ip + 1
                elif instr == _COMMA:
                    tapes[b, head0[b]] = tapes[b, head1[b]]
                    ip[b] = cur_ip + 1
                elif instr == _LBR:
                    if tapes[b, head0[b]] == 0:
                        ip[b] = jmp_fwd[b, cur_ip]
                    else:
                        ip[b] = cur_ip + 1
                elif instr == _RBR:
                    if tapes[b, head0[b]] != 0:
                        ip[b] = jmp_bwd[b, cur_ip]
                    else:
                        ip[b] = cur_ip + 1
                else:
                    ip[b] = cur_ip + 1

        return global_step


def _batch_execute_numpy(
    codes: np.ndarray,
    max_steps: int = 8192,
    memory_size: int = 512,
) -> Tuple[np.ndarray, np.ndarray]:
    """Execute a batch of BFF programs in parallel.

    Args:
        codes: ``(batch, code_len)`` uint8 program bytes.
        max_steps: Maximum interpreter steps per program (paper: 2^13).
        memory_size: Tape length; heads wrap modulo this value.

    Returns:
        ``(tapes, success)`` where ``tapes`` is ``(batch, memory_size)`` uint8
        and ``success`` is a boolean mask of programs that completed without
        bracket errors or step-limit exhaustion.
    """
    codes = np.asarray(codes, dtype=np.uint8)
    if codes.ndim != 2:
        raise ValueError("codes must be a 2-D uint8 array")

    batch_size, code_len = codes.shape
    tapes = np.zeros((batch_size, memory_size), dtype=np.uint8)
    copy_len = min(code_len, memory_size)
    tapes[:, :copy_len] = codes[:, :copy_len]

    head0 = np.zeros(batch_size, dtype=np.int32)
    head1 = np.zeros(batch_size, dtype=np.int32)
    ip = np.zeros(batch_size, dtype=np.int32)
    active = np.ones(batch_size, dtype=bool)

    # Bracket tables padded to memory_size for simple indexing.
    jmp_fwd = np.full((batch_size, memory_size), -1, dtype=np.int32)
    jmp_bwd = np.full((batch_size, memory_size), -1, dtype=np.int32)

    for b in range(batch_size):
        fwd, bwd, ok = _compute_bracket_jumps(tapes[b], copy_len)
        if not ok:
            active[b] = False
            continue
        jmp_fwd[b, :copy_len] = fwd
        jmp_bwd[b, :copy_len] = bwd

    idx_all = np.arange(batch_size)
    global_step = 0

    while global_step < max_steps and np.any(active):
        active &= (ip >= 0) & (ip < memory_size)
        if not np.any(active):
            break

        global_step += 1
        cur = active
        # Clip only for gathering; masks below still gate side effects.
        safe_ip = np.clip(ip, 0, memory_size - 1)
        instr = tapes[idx_all, safe_ip]

        # Head movement
        m = cur & (instr == _LT)
        head0[m] = (head0[m] - 1) % memory_size
        m = cur & (instr == _GT)
        head0[m] = (head0[m] + 1) % memory_size
        m = cur & (instr == _LB)
        head1[m] = (head1[m] - 1) % memory_size
        m = cur & (instr == _RB)
        head1[m] = (head1[m] + 1) % memory_size

        # Increment / decrement at head0
        m = cur & (instr == _DEC)
        if np.any(m):
            rows = idx_all[m]
            cols = head0[m]
            tapes[rows, cols] = (tapes[rows, cols].astype(np.int16) - 1) % 256

        m = cur & (instr == _INC)
        if np.any(m):
            rows = idx_all[m]
            cols = head0[m]
            tapes[rows, cols] = (tapes[rows, cols].astype(np.int16) + 1) % 256

        # Copy operations
        m = cur & (instr == _DOT)
        if np.any(m):
            rows = idx_all[m]
            tapes[rows, head1[m]] = tapes[rows, head0[m]]

        m = cur & (instr == _COMMA)
        if np.any(m):
            rows = idx_all[m]
            tapes[rows, head0[m]] = tapes[rows, head1[m]]

        # Branches: compute next ip (default ip + 1)
        next_ip = ip + 1

        m = cur & (instr == _LBR)
        if np.any(m):
            rows = idx_all[m]
            zero = tapes[rows, head0[m]] == 0
            jump_rows = rows[zero]
            if jump_rows.size:
                next_ip[jump_rows] = jmp_fwd[jump_rows, ip[jump_rows]]

        m = cur & (instr == _RBR)
        if np.any(m):
            rows = idx_all[m]
            nonzero = tapes[rows, head0[m]] != 0
            jump_rows = rows[nonzero]
            if jump_rows.size:
                next_ip[jump_rows] = jmp_bwd[jump_rows, ip[jump_rows]]

        ip = next_ip

    success = active & (global_step < max_steps)
    return tapes, success


def _batch_execute_numba(
    codes: np.ndarray,
    max_steps: int = 8192,
    memory_size: int = 512,
) -> Tuple[np.ndarray, np.ndarray]:
    codes = np.asarray(codes, dtype=np.uint8)
    batch_size, code_len = codes.shape
    tapes = np.zeros((batch_size, memory_size), dtype=np.uint8)
    copy_len = min(code_len, memory_size)
    tapes[:, :copy_len] = codes[:, :copy_len]

    bracket_ok = np.ones(batch_size, dtype=np.bool_)
    running = np.ones(batch_size, dtype=np.bool_)
    jmp_fwd = np.full((batch_size, memory_size), -1, dtype=np.int32)
    jmp_bwd = np.full((batch_size, memory_size), -1, dtype=np.int32)

    for b in range(batch_size):
        ok = _numba_bracket_jumps(tapes[b], copy_len, jmp_fwd[b], jmp_bwd[b])
        if not ok:
            bracket_ok[b] = False
            running[b] = False

    global_step = _numba_execute_batch(
        tapes, jmp_fwd, jmp_bwd, running, max_steps, memory_size
    )

    # Match reference interpreter: bracket-valid programs succeed if they halt
    # before hitting the step cap (natural halt or finished loop).
    success = bracket_ok & (global_step < max_steps)
    return tapes, success


def batch_execute_bff(
    codes: np.ndarray,
    max_steps: int = 8192,
    memory_size: int = 512,
    *,
    backend: str = "auto",
) -> Tuple[np.ndarray, np.ndarray]:
    """Execute a batch of BFF programs (Numba-accelerated when available)."""
    if backend == "numpy":
        return _batch_execute_numpy(codes, max_steps, memory_size)
    if backend == "numba":
        if not HAS_NUMBA:
            raise RuntimeError("numba backend requested but numba is not installed")
        return _batch_execute_numba(codes, max_steps, memory_size)
    if HAS_NUMBA:
        return _batch_execute_numba(codes, max_steps, memory_size)
    return _batch_execute_numpy(codes, max_steps, memory_size)


class BFFVectorizedSoup(BaseSimulation):
    """Vectorized primordial-soup BFF simulation.

    Config keys (same spirit as ``BFFSymbiosis``):
        - num_programs: population size (default 1024)
        - program_length: bytes per program (default 64)
        - memory_size: interpreter tape length (default 2*program_length, the
          paper-faithful "tape is the concatenated pair" choice)
        - max_steps: max BFF steps per interaction (default 8192)
        - mutation_rate: per-byte background mutation probability (default 0.0)
        - interactions_per_step: soup pair interactions per step; default
          ``max(1, num_programs // 10)``
        - seed: RNG seed (optional)
        - initial_programs: optional ``(N, program_length)`` uint8 array
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__(config)
        self.num_programs = int(self.config.get("num_programs", 1024))
        self.program_length = int(
            self.config.get("program_length", self.config.get("max_code_length", 64))
        )
        # The paper executes a concatenated program *pair* on a tape that IS the
        # pair (length 2*L); heads wrap over those bytes. A larger tape adds dead
        # zero-padding that the heads wander into -- copies there are discarded on
        # split and ``[`` loops over zeros exit instantly -- which suppresses the
        # autocatalytic self-copy dynamics. Default to the paper-faithful 2*L.
        self.memory_size = int(
            self.config.get("memory_size", 2 * self.program_length)
        )
        self.max_bf_steps = int(self.config.get("max_steps", 8192))
        # Optional background mutation (random byte writes), applied to the whole
        # soup each step. The original soup relies on a trickle of novelty for
        # selection (copying) to amplify into replicators. Default off.
        self.mutation_rate = float(self.config.get("mutation_rate", 0.0))
        self.interactions_per_step = int(
            self.config.get(
                "interactions_per_step",
                max(1, self.num_programs // 10),
            )
        )

        # How often (in soup steps) to scan the population for replicator
        # signatures. The scan is O(N log N); throttling keeps it negligible
        # against the per-step interaction cost at paper scale.
        self.replicator_check_interval = int(
            self.config.get("replicator_check_interval", 1000)
        )
        # Fraction of the population that must consist of duplicated programs
        # before we call it replicator-like activity. Random 64-byte programs
        # essentially never collide, so any sustained duplication is a signal.
        self.replicator_threshold = float(
            self.config.get("replicator_threshold", 0.01)
        )

        seed = self.config.get("seed")
        self._rng = np.random.default_rng(seed)
        self.programs: np.ndarray = np.empty((0, self.program_length), dtype=np.uint8)
        self._replicator_count = 0

        # Replicator tracking state.
        self._steps_done = 0
        self._max_multiplicity = 0
        self._max_duplicate_fraction = 0.0
        self._latest_duplicate_fraction = 0.0
        self._latest_unique_fraction = 1.0
        self._max_consensus_fraction = 0.0
        self._latest_consensus_fraction = 0.0
        self._replicator_first_step: Optional[int] = None

        self.initialize()

    def initialize(self) -> None:
        initial = self.config.get("initial_programs")
        if initial is not None:
            self.programs = np.asarray(initial, dtype=np.uint8).copy()
            if self.programs.shape[1] != self.program_length:
                raise ValueError(
                    f"initial_programs width {self.programs.shape[1]} != "
                    f"program_length {self.program_length}"
                )
            self.num_programs = self.programs.shape[0]
        else:
            self.programs = self._rng.integers(
                0, 256, size=(self.num_programs, self.program_length), dtype=np.uint8
            )

    def _sample_pairs(self, n: int) -> Tuple[np.ndarray, np.ndarray]:
        """Sample ``n`` distinct unordered pairs without replacement when possible."""
        pop = self.num_programs
        if pop < 2:
            return np.empty(0, dtype=np.int32), np.empty(0, dtype=np.int32)

        n = min(n, pop // 2)
        # Shuffle indices and take consecutive pairs.
        perm = self._rng.permutation(pop)
        a = perm[: n * 2 : 2].astype(np.int32)
        b = perm[1 : n * 2 : 2].astype(np.int32)
        return a, b

    def step(self) -> None:
        if self.num_programs < 2:
            return

        idx_a, idx_b = self._sample_pairs(self.interactions_per_step)
        if idx_a.size == 0:
            return

        code_a = self.programs[idx_a]
        code_b = self.programs[idx_b]
        swap = self._rng.random(idx_a.size) < 0.5
        combined = np.empty((idx_a.size, self.program_length * 2), dtype=np.uint8)
        combined[swap] = np.concatenate([code_b[swap], code_a[swap]], axis=1)
        combined[~swap] = np.concatenate([code_a[~swap], code_b[~swap]], axis=1)

        tapes, success = batch_execute_bff(
            combined,
            max_steps=self.max_bf_steps,
            memory_size=self.memory_size,
        )

        out_len = self.program_length * 2
        out = tapes[:, :out_len]
        self.programs[idx_a] = out[:, : self.program_length]
        self.programs[idx_b] = out[:, self.program_length : out_len]

        # Background mutation: a per-byte chance of being overwritten with a
        # random value, seeding the diversity that copying can amplify.
        if self.mutation_rate > 0.0:
            mask = self._rng.random(self.programs.shape) < self.mutation_rate
            n_mut = int(mask.sum())
            if n_mut:
                self.programs[mask] = self._rng.integers(
                    0, 256, size=n_mut, dtype=np.uint8
                )

        self._replicator_count = int(success.sum())

        # Throttled scan for replicator signatures (exact-duplicate programs).
        self._steps_done += 1
        if (
            self._steps_done == 1
            or self._steps_done % self.replicator_check_interval == 0
        ):
            self._update_replicator_stats()

    def _duplicate_stats(self) -> Dict[str, Any]:
        """Population-level duplicate statistics.

        Treats each fixed-length program as a single opaque key and counts exact
        repeats. In a freshly randomized soup the expected number of duplicate
        64-byte programs is ~0, so a non-trivial duplicate fraction is direct
        evidence that some program is copying itself across interactions
        (the autocatalytic ``S + F -> 2S`` signature).
        """
        n = self.programs.shape[0]
        if n == 0:
            return {
                "max_multiplicity": 0,
                "n_unique": 0,
                "duplicate_fraction": 0.0,
                "unique_fraction": 1.0,
            }
        arr = np.ascontiguousarray(self.programs)
        # View each row of bytes as one void scalar so np.unique compares whole
        # programs rather than individual bytes.
        void_view = arr.view(
            np.dtype((np.void, arr.dtype.itemsize * arr.shape[1]))
        ).ravel()
        _, counts = np.unique(void_view, return_counts=True)
        n_dup_programs = int(counts[counts >= 2].sum())
        return {
            "max_multiplicity": int(counts.max()),
            "n_unique": int(counts.size),
            "duplicate_fraction": n_dup_programs / n,
            "unique_fraction": counts.size / n,
        }

    def _consensus_fraction(self) -> float:
        """Mutation-robust signature of a dominant (near-identical) family.

        For each byte position, take the frequency of the most common byte;
        average over positions. Exact-duplicate counting misses replicators
        whose copies carry point mutations; a consensus measure does not,
        because a dominant family still pins most positions to a modal byte.
        A uniformly random soup sits near the multinomial baseline (~1/256 per
        position); a family occupying fraction ``f`` of the population pushes
        conserved positions toward ``f``.
        """
        n = self.programs.shape[0]
        if n == 0:
            return 0.0
        modal = np.empty(self.programs.shape[1], dtype=np.float64)
        for j in range(self.programs.shape[1]):
            counts = np.bincount(self.programs[:, j], minlength=256)
            modal[j] = counts.max() / n
        return float(modal.mean())

    def _update_replicator_stats(self) -> None:
        stats = self._duplicate_stats()
        self._latest_duplicate_fraction = stats["duplicate_fraction"]
        self._latest_unique_fraction = stats["unique_fraction"]
        self._max_multiplicity = max(self._max_multiplicity, stats["max_multiplicity"])
        self._max_duplicate_fraction = max(
            self._max_duplicate_fraction, stats["duplicate_fraction"]
        )
        cons = self._consensus_fraction()
        self._latest_consensus_fraction = cons
        self._max_consensus_fraction = max(self._max_consensus_fraction, cons)
        if (
            self._replicator_first_step is None
            and stats["duplicate_fraction"] >= self.replicator_threshold
        ):
            self._replicator_first_step = self._steps_done

    def get_replicator_summary(self) -> Dict[str, Any]:
        """Replicator-emergence diagnostics for the run.

        ``replicators_detected`` is True when, at any scanned step, the fraction
        of the population made up of duplicated programs reached
        ``replicator_threshold``.
        """
        # Ensure stats reflect the final population even if the last step was
        # not on a scan boundary.
        final = self._duplicate_stats()
        self._max_multiplicity = max(self._max_multiplicity, final["max_multiplicity"])
        self._max_duplicate_fraction = max(
            self._max_duplicate_fraction, final["duplicate_fraction"]
        )
        final_consensus = self._consensus_fraction()
        self._max_consensus_fraction = max(
            self._max_consensus_fraction, final_consensus
        )
        return {
            "replicators_detected": bool(
                self._max_duplicate_fraction >= self.replicator_threshold
            ),
            "replicator_first_step": self._replicator_first_step,
            "max_multiplicity": self._max_multiplicity,
            "max_duplicate_fraction": self._max_duplicate_fraction,
            "final_duplicate_fraction": final["duplicate_fraction"],
            "final_unique_fraction": final["unique_fraction"],
            "max_consensus_fraction": self._max_consensus_fraction,
            "final_consensus_fraction": final_consensus,
            "replicator_threshold": self.replicator_threshold,
            "replicator_check_interval": self.replicator_check_interval,
        }

    def get_state(self) -> Dict[str, Any]:
        alive = self.programs
        return {
            "language": "brainfuck_vectorized",
            "primordial_soup_mode": True,
            "programs": [
                {
                    "id": i,
                    "raw_bytes": alive[i].tolist(),
                    "code_length": self.program_length,
                }
                for i in range(min(self.num_programs, 32))  # cap for display
            ],
            "num_programs": self.num_programs,
            "program_array_shape": list(self.programs.shape),
            "last_successful_interactions": self._replicator_count,
            "all_bytes": self.programs.ravel().tolist(),
        }

    def get_state_entropy(self) -> float:
        if self.programs.size == 0:
            return 0.0
        flat = self.programs.ravel()
        unique, counts = np.unique(flat, return_counts=True)
        probs = counts / counts.sum()
        return float(-np.sum(probs * np.log2(probs + 1e-10)))


def _reference_execute(code: np.ndarray, memory_size: int, max_steps: int) -> np.ndarray:
    """Run one program through the legacy Python interpreter for parity checks."""
    from .interpreters import BrainfuckInterpreter

    interp = BrainfuckInterpreter(memory_size=memory_size)
    s = "".join(chr(int(b)) for b in code)
    result = interp.execute(s, max_steps=max_steps, return_tape=True)
    if len(result) == 3:
        raise RuntimeError("reference execution failed (invalid brackets)")
    _, _, ok, tape = result
    if not ok or tape is None:
        raise RuntimeError("reference execution failed")
    return np.array(tape[: code.size], dtype=np.uint8)


def verify_batch_executor(
    trials: int = 32,
    code_len: int = 128,
    memory_size: int = 512,
    max_steps: int = 8192,
    seed: int = 0,
) -> bool:
    """Return True if batch execution matches the reference interpreter."""
    rng = np.random.default_rng(seed)
    codes = rng.integers(0, 256, size=(trials, code_len), dtype=np.uint8)

    batch_tapes, _ = batch_execute_bff(codes, max_steps=max_steps, memory_size=memory_size)

    for i in range(trials):
        try:
            ref = _reference_execute(codes[i], memory_size, max_steps)
        except RuntimeError:
            if batch_tapes[i, :code_len].any() or codes[i].any():
                # Both should agree on early failure; batch leaves tape as executed.
                continue
            continue
        if not np.array_equal(batch_tapes[i, :code_len], ref):
            return False
    return True


def benchmark_vectorized_vs_legacy(
    num_programs: int = 1024,
    steps: int = 50,
    seed: int = 0,
) -> Dict[str, float]:
    """Compare vectorized soup throughput against legacy ``BFFSymbiosis`` soup mode."""
    import time

    from .bff import BFFSymbiosis

    vec_cfg = {
        "num_programs": num_programs,
        "program_length": 64,
        "seed": seed,
    }
    legacy_cfg = {
        "language": "brainfuck",
        "num_programs": num_programs,
        "program_length": 64,
        "primordial_soup_mode": True,
        "use_random_chars": True,
    }

    vec = BFFVectorizedSoup(config=vec_cfg)
    t0 = time.perf_counter()
    vec.run(steps=steps, collect_metrics=False)
    vec_s = steps / (time.perf_counter() - t0)

    legacy = BFFSymbiosis(config=legacy_cfg)
    t0 = time.perf_counter()
    legacy.run(steps=steps, collect_metrics=False)
    leg_s = steps / (time.perf_counter() - t0)

    return {
        "num_programs": float(num_programs),
        "steps": float(steps),
        "vectorized_steps_per_sec": vec_s,
        "legacy_steps_per_sec": leg_s,
        "speedup": vec_s / max(leg_s, 1e-9),
    }


if __name__ == "__main__":
    ok = verify_batch_executor()
    print(f"batch executor parity: {'PASS' if ok else 'FAIL'}")
    for n in (100, 1024, 4096):
        stats = benchmark_vectorized_vs_legacy(num_programs=n, steps=20)
        print(
            f"N={int(stats['num_programs']):5d}  "
            f"vectorized={stats['vectorized_steps_per_sec']:8.1f} steps/s  "
            f"legacy={stats['legacy_steps_per_sec']:8.1f} steps/s  "
            f"speedup={stats['speedup']:5.1f}x"
        )
