#!/usr/bin/env python3
"""Run long primordial-soup BFF simulations with the vectorized engine.

Example:
    python run_bff_vectorized.py --programs 131072 --steps 100000 --seed 42
    python run_bff_vectorized.py --programs 4096 --steps 5000 --metrics
"""

from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

from simulations.symbiosis.bff_vectorized import BFFVectorizedSoup, HAS_NUMBA


def main() -> None:
    parser = argparse.ArgumentParser(description="Vectorized BFF primordial-soup runner")
    parser.add_argument("--programs", type=int, default=4096, help="Population size")
    parser.add_argument("--steps", type=int, default=1000, help="Soup steps to run")
    parser.add_argument("--program-length", type=int, default=64)
    parser.add_argument(
        "--memory-size",
        type=int,
        default=None,
        help="Interpreter tape length (default: 2*program_length, paper-faithful)",
    )
    parser.add_argument(
        "--mutation-rate",
        type=float,
        default=None,
        help="Per-byte background mutation probability (default 0.0)",
    )
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument(
        "--interactions-per-step",
        type=int,
        default=None,
        help="Defaults to max(1, programs // 10)",
    )
    parser.add_argument(
        "--metrics",
        action="store_true",
        help="Collect entropy metrics each step (slower)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("data/processed/bff_vectorized/run_summary.json"),
    )
    args = parser.parse_args()

    if os.environ.get("BFF_PROGRAMS"):
        args.programs = int(os.environ["BFF_PROGRAMS"])
    if os.environ.get("BFF_STEPS"):
        args.steps = int(os.environ["BFF_STEPS"])
    if args.seed is None and os.environ.get("BFF_SEED"):
        args.seed = int(os.environ["BFF_SEED"])
    if str(args.output) == str(Path("data/processed/bff_vectorized/run_summary.json")):
        if env_out := os.environ.get("BFF_OUTPUT"):
            args.output = Path(env_out)
    if args.memory_size is None and os.environ.get("BFF_MEMORY_SIZE"):
        args.memory_size = int(os.environ["BFF_MEMORY_SIZE"])
    if args.mutation_rate is None and os.environ.get("BFF_MUTATION_RATE"):
        args.mutation_rate = float(os.environ["BFF_MUTATION_RATE"])

    cfg = {
        "num_programs": args.programs,
        "program_length": args.program_length,
        "seed": args.seed,
    }
    if args.interactions_per_step is not None:
        cfg["interactions_per_step"] = args.interactions_per_step
    if args.memory_size is not None:
        cfg["memory_size"] = args.memory_size
    if args.mutation_rate is not None:
        cfg["mutation_rate"] = args.mutation_rate

    print(f"numba accelerator: {'on' if HAS_NUMBA else 'off (pip install numba)'}")
    print(f"population={args.programs:,}  steps={args.steps:,}")

    sim = BFFVectorizedSoup(config=cfg)
    t0 = time.perf_counter()
    sim.run(steps=args.steps, collect_metrics=args.metrics)
    elapsed = time.perf_counter() - t0

    summary = sim.get_metrics_summary() if args.metrics else {}
    hoe = sim.get_high_order_entropy(return_reliability=True)
    replicators = sim.get_replicator_summary()

    result = {
        "num_programs": args.programs,
        "steps": args.steps,
        "memory_size": sim.memory_size,
        "mutation_rate": sim.mutation_rate,
        "elapsed_sec": elapsed,
        "steps_per_sec": args.steps / max(elapsed, 1e-9),
        "seed": args.seed,
        "numba": HAS_NUMBA,
        "final_high_order_entropy": hoe[0],
        "high_order_entropy_reliable": hoe[1],
        "replicators": replicators,
        "metrics_summary": summary,
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, "w") as f:
        json.dump(result, f, indent=2)

    print(f"done in {elapsed:.1f}s ({result['steps_per_sec']:.1f} steps/s)")
    print(f"final HOE={hoe[0]:.4f}  reliable={hoe[1]}")
    print(
        f"replicators_detected={replicators['replicators_detected']}  "
        f"max_dup_frac={replicators['max_duplicate_fraction']:.4f}  "
        f"max_mult={replicators['max_multiplicity']}"
    )
    print(f"saved {args.output}")
    # Emit the full result as a single log line so it survives even when the
    # machine's ephemeral filesystem is reclaimed before the file is fetched.
    print("RESULT_JSON " + json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
