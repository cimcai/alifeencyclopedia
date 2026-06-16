#!/usr/bin/env python3
"""Mutation-rate sweep for spontaneous self-replicator emergence in BFF soup.

Question: does a small background mutation rate *suppress* emergence (rather than
aid it), and is there a threshold / optimal nonzero rate?

Key methodological points:
  * Corrected, paper-faithful config: tape = 2*program_length.
  * Two readouts, because they disagree under mutation:
      - exact-duplicate fraction (byte-identical copies)
      - consensus fraction (mutation-robust: per-position modal byte frequency,
        averaged over positions). A mutated replicator family is invisible to
        exact-duplicate counting but shows up in consensus.
  * Budget (200k steps ~ 164M interactions) is ~2x the slowest zero-mutation
    emergence time (~82M), so "no emergence" is not just "needs more time."
  * Emergence is declared on the consensus signal (robust); we also record the
    exact-duplicate signal for comparison.

Outputs:
  data/processed/bff_vectorized/mutation_sweep.json
  data/processed/bff_vectorized/mutation_sweep.csv
  data/processed/bff_vectorized/mutation_sweep.png
"""
from __future__ import annotations

import csv
import json
import os
import sys
import time
import traceback
from multiprocessing import Pool
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))

# --- Experiment grid -------------------------------------------------------
RATES = [0.0, 1e-6, 3e-6, 1e-5, 3e-5, 1e-4, 3e-4, 1e-3]
SEEDS = [11, 22, 33, 44]
N = 8192
PROGRAM_LENGTH = 64
MEMORY_SIZE = 2 * PROGRAM_LENGTH          # paper-faithful tape
STEPS = 200_000                           # ~164M interactions (~2x control)
EVERY = 10_000
CONS_THRESH = 0.05                        # consensus emergence (baseline ~0.006)
DUP_THRESH = 0.02                         # exact-duplicate emergence (for compare)
OUT_DIR = REPO / "data" / "processed" / "bff_vectorized"


def run_job(args):
    try:
        return _run_job(args)
    except Exception as exc:  # never let a worker crash tear down the pool
        rate, seed = args
        print(f"  rate={rate:<8g} seed={seed:<3d} -> ERROR: {exc}", flush=True)
        traceback.print_exc()
        return {"mutation_rate": rate, "seed": seed, "emerged": False,
                "error": str(exc), "trajectory": []}


def _run_job(args):
    rate, seed = args
    from simulations.symbiosis.bff_vectorized import BFFVectorizedSoup

    sim = BFFVectorizedSoup(
        config={
            "num_programs": N,
            "program_length": PROGRAM_LENGTH,
            "memory_size": MEMORY_SIZE,
            "mutation_rate": rate,
            "seed": seed,
        }
    )
    ipps = sim.interactions_per_step
    t0 = time.perf_counter()
    done = 0
    cons_emerge_inter = None
    dup_emerge_inter = None
    traj = []
    while done < STEPS:
        sim.run(steps=EVERY, collect_metrics=False)
        done += EVERY
        d = sim._duplicate_stats()
        cons = sim._consensus_fraction()
        H = float(sim.get_state_entropy())
        traj.append([done * ipps, d["duplicate_fraction"], cons, H])
        if dup_emerge_inter is None and d["duplicate_fraction"] >= DUP_THRESH:
            dup_emerge_inter = done * ipps
        if cons_emerge_inter is None and cons >= CONS_THRESH:
            cons_emerge_inter = done * ipps
            break  # robust signal reached; stop early
    final = sim._duplicate_stats()
    rec = {
        "mutation_rate": rate,
        "seed": seed,
        "emerged": cons_emerge_inter is not None,
        "consensus_emergence_interactions": cons_emerge_inter,
        "dup_emergence_interactions": dup_emerge_inter,
        "final_dup_frac": final["duplicate_fraction"],
        "final_consensus": sim._consensus_fraction(),
        "final_max_mult": final["max_multiplicity"],
        "final_Hbyte": float(sim.get_state_entropy()),
        "steps_run": done,
        "interactions_per_step": ipps,
        "elapsed_sec": time.perf_counter() - t0,
        "trajectory": traj,
    }
    tag = ("EMERGED@%.0fM" % (cons_emerge_inter / 1e6)) if cons_emerge_inter else "none"
    print(f"  rate={rate:<8g} seed={seed:<3d} -> {tag} "
          f"(cons={rec['final_consensus']:.3f} dup={final['duplicate_fraction']:.4f} "
          f"H={rec['final_Hbyte']:.3f}) [{rec['elapsed_sec']:.0f}s]", flush=True)
    return rec


def make_plot(records, out_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np

    rates = sorted(set(r["mutation_rate"] for r in records))
    nonzero = [r for r in rates if r > 0]
    zero_pos = (min(nonzero) / 3.0) if nonzero else 1e-7

    def xpos(r):
        return zero_pos if r == 0 else r

    prob, x = [], []
    med_time = []
    sx, sy = [], []
    for r in rates:
        recs = [rec for rec in records if rec["mutation_rate"] == r]
        em = [rec for rec in recs if rec["emerged"]]
        prob.append(len(em) / len(recs))
        x.append(xpos(r))
        ts = [rec["consensus_emergence_interactions"] / 1e6 for rec in em]
        med_time.append(np.median(ts) if ts else np.nan)
        for t in ts:
            sx.append(xpos(r))
            sy.append(t)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
    ax1.plot(x, prob, "o-", color="#1f77b4", lw=2, ms=7)
    ax1.set_xscale("log")
    ax1.set_xlabel("Background mutation rate (per byte per step)")
    ax1.set_ylabel("Emergence probability")
    ax1.set_ylim(-0.05, 1.05)
    ax1.set_title("(a) Probability of replicator emergence")
    ax1.grid(True, alpha=0.3)

    ax2.scatter(sx, sy, color="#ff7f0e", alpha=0.6, zorder=3)
    ax2.plot(x, med_time, "s-", color="#d62728", lw=2, ms=6, label="median")
    ax2.set_xscale("log")
    ax2.set_xlabel("Background mutation rate (per byte per step)")
    ax2.set_ylabel("Time to emergence (M interactions)")
    ax2.set_title("(b) Time to emergence (emergent runs)")
    ax2.grid(True, alpha=0.3)
    ax2.legend()

    for ax in (ax1, ax2):
        ticks = [zero_pos] + nonzero
        ax.set_xticks(ticks)
        ax.set_xticklabels(["0"] + [f"{r:g}" for r in nonzero], rotation=30)

    fig.suptitle(
        f"BFF spontaneous emergence vs background mutation "
        f"(N={N}, tape={MEMORY_SIZE}, {len(SEEDS)} seeds/rate, "
        f"consensus>={CONS_THRESH}, budget {STEPS//1000}k steps)",
        fontsize=11,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    fig.savefig(out_png, dpi=150, facecolor="white")
    print(f"saved plot -> {out_png}", flush=True)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    jobs = [(r, s) for r in RATES for s in SEEDS]
    workers = min(len(jobs), max(1, (os.cpu_count() or 2) - 2))
    print(f"[mutation sweep v2] {len(jobs)} jobs, {workers} workers, "
          f"rates={RATES}, seeds={SEEDS}", flush=True)
    t0 = time.perf_counter()
    # Incremental, crash-proof: fresh process per task (max_tasks_per_child=1)
    # and append each result to a JSONL the moment it lands.
    jsonl_path = OUT_DIR / "mutation_sweep.jsonl"
    jsonl_path.unlink(missing_ok=True)
    records = []
    # Fresh process per task (maxtasksperchild=1) avoids numba state buildup
    # that previously killed workers; imap_unordered streams results so each is
    # written the moment it lands.
    with Pool(processes=workers, maxtasksperchild=1) as pool:
        for rec in pool.imap_unordered(run_job, jobs):
            records.append(rec)
            with open(jsonl_path, "a") as jf:
                jf.write(json.dumps(rec) + "\n")
    print(f"[mutation sweep v2] done in {time.perf_counter()-t0:.0f}s "
          f"({len(records)}/{len(jobs)} records)", flush=True)

    # Strip trajectories from the flat CSV; keep them in JSON.
    with open(OUT_DIR / "mutation_sweep.json", "w") as f:
        json.dump({"grid": {"rates": RATES, "seeds": SEEDS, "N": N,
                            "memory_size": MEMORY_SIZE, "steps": STEPS,
                            "cons_thresh": CONS_THRESH, "dup_thresh": DUP_THRESH},
                   "records": records}, f, indent=2)
    flat_fields = ["mutation_rate", "seed", "emerged",
                   "consensus_emergence_interactions", "dup_emergence_interactions",
                   "final_dup_frac", "final_consensus", "final_max_mult",
                   "final_Hbyte", "steps_run", "interactions_per_step",
                   "elapsed_sec", "error"]
    with open(OUT_DIR / "mutation_sweep.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=flat_fields)
        w.writeheader()
        for rec in records:
            w.writerow({k: rec.get(k) for k in flat_fields})

    print("\n=== SUMMARY (consensus-based emergence by rate) ===", flush=True)
    for r in RATES:
        recs = [rec for rec in records if rec["mutation_rate"] == r]
        em = [rec for rec in recs if rec["emerged"]]
        ts = sorted(rec["consensus_emergence_interactions"] for rec in em)
        med = (ts[len(ts) // 2] / 1e6) if ts else None
        med_str = f"{med:.1f}M" if med is not None else "  -- "
        meanc = sum(rec.get("final_consensus", 0.0) for rec in recs) / len(recs)
        print(f"  rate={r:<9g} emerged {len(em)}/{len(recs)}  median={med_str}  "
              f"mean_final_consensus={meanc:.3f}", flush=True)

    make_plot(records, OUT_DIR / "mutation_sweep.png")


if __name__ == "__main__":
    main()
