#!/usr/bin/env python3
"""Robustness study for the damage-spreading measure.

The cross-system paper argues that damage spreading is the *trustworthy*,
representation-light axis. A reviewer will rightly ask whether that ranking is
an artifact of the two arbitrary choices we hold fixed in the main battery:

  1. the measurement horizon (default 30 steps), and
  2. the divergence metric (positionwise Hamming over the canonical stream).

This script re-runs the exact damage-spreading protocol from
``analysis.metrics.complexity_measures`` while sweeping the horizon over
{10, 30, 100, 300} steps and swapping in an alignment-free Jensen--Shannon
divergence between symbol histograms. If the *ordering* of systems is preserved
under both perturbations, the central claim is robust rather than tuned.

Outputs (data/processed/complexity_measures/):
  - damage_robustness.json  : per-system, per-(horizon, metric) mean +/- SD
  - damage_robustness.csv   : tidy long-form table
  - damage_robustness.png   : horizon curves (Hamming) + rank-agreement panel

Usage:
    python scripts/experiments/damage_robustness.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
import pandas as pd

from analysis.metrics.complexity_measures import (
    _build,
    _canonical,
    _seed_everything,
    _DIVERGENCE_METRICS,
)
from generate_all_metrics_data import SIMULATIONS

EXCLUDE = {"xenobots"}
HORIZONS = [10, 30, 100, 300]
METRICS = ["hamming", "jsd"]
SEEDS = [12345 + i for i in range(5)]
BURN_IN = 5

# The BFF program soups are ~1-2k-symbol batch VMs; a 300-step horizon over five
# seeded twin pairs costs tens of minutes and only re-confirms that they are
# frozen (damage ~1e-3 at every shorter horizon). Cap them so the sweep stays
# tractable; the capped cells are recorded as N/A with a reason, not fabricated.
MAX_HORIZON = {"bff_brainfuck": 100, "bff_forth": 100}


def damage_all_metrics(sim_class, config, horizon, seeds):
    """Per-seed divergences for *all* metrics at one horizon, in a single pass.

    Mirrors the protocol in complexity_measures.damage_spreading exactly
    (reproducibility gate, single-site perturbation, common random numbers) but
    runs each twin pair once and applies every divergence metric to the same
    final states -- so the metrics are compared on identical trajectories and
    the expensive simulation is not repeated per metric.

    Returns ``{metric_name: [per-seed values]}`` or ``(None, reason)``.
    """
    samples = {m: [] for m in METRICS}
    for seed in seeds:
        try:
            ref = _build(sim_class, config, seed)
            ref.run(steps=BURN_IN, collect_metrics=False)
            ref_burn = _canonical(ref).copy()
            twin = _build(sim_class, config, seed)
            twin.run(steps=BURN_IN, collect_metrics=False)
            twin_burn = _canonical(twin).copy()
        except Exception as exc:  # noqa: BLE001
            return None, f"build/burn-in failed: {exc}"

        if ref_burn.size == 0 or twin_burn.size == 0:
            return None, "empty canonical state"
        if _DIVERGENCE_METRICS["hamming"](ref_burn, twin_burn) > 0.0:
            return None, "not reproducible from seed"

        rng = np.random.RandomState(seed)
        try:
            if not bool(twin.perturb(rng)):
                return None, "no perturbable state"
        except Exception as exc:  # noqa: BLE001
            return None, f"perturb() failed: {exc}"

        horizon_seed = seed + 100_000
        try:
            _seed_everything(horizon_seed)
            ref.run(steps=horizon, collect_metrics=False)
            _seed_everything(horizon_seed)
            twin.run(steps=horizon, collect_metrics=False)
        except Exception as exc:  # noqa: BLE001
            return None, f"horizon run failed: {exc}"

        ref_final, twin_final = _canonical(ref), _canonical(twin)
        for m in METRICS:
            samples[m].append(_DIVERGENCE_METRICS[m](ref_final, twin_final))
    return samples, None


def main() -> None:
    out_dir = Path("data/processed/complexity_measures")
    out_dir.mkdir(parents=True, exist_ok=True)

    records = []
    print("=" * 78)
    print("Damage-spreading robustness sweep (horizon x metric)")
    print("=" * 78)
    for name, (sim_class, config) in SIMULATIONS.items():
        if name in EXCLUDE:
            continue
        print(f"\n[{name}]", flush=True)
        cap = MAX_HORIZON.get(name)
        for horizon in HORIZONS:
            if cap is not None and horizon > cap:
                for metric_name in METRICS:
                    records.append({
                        "system": name, "metric": metric_name, "horizon": horizon,
                        "mean": None, "std": None, "median": None,
                        "iqr_lo": None, "iqr_hi": None,
                        "reason": f"skipped (horizon > {cap}, compute budget)",
                    })
                print(f"  h={horizon:<4d} skipped (compute budget)")
                continue

            result, reason = damage_all_metrics(sim_class, config, horizon, SEEDS)
            if result is None:
                for metric_name in METRICS:
                    records.append({
                        "system": name, "metric": metric_name, "horizon": horizon,
                        "mean": None, "std": None, "median": None,
                        "iqr_lo": None, "iqr_hi": None, "reason": reason,
                    })
                print(f"  h={horizon:<4d} N/A ({reason})")
                continue

            for metric_name in METRICS:
                arr = np.array([s for s in result[metric_name] if s == s])
                if arr.size == 0:
                    records.append({
                        "system": name, "metric": metric_name, "horizon": horizon,
                        "mean": None, "std": None, "median": None,
                        "iqr_lo": None, "iqr_hi": None, "reason": "no finite samples",
                    })
                    continue
                rec = {
                    "system": name, "metric": metric_name, "horizon": horizon,
                    "mean": float(arr.mean()), "std": float(arr.std()),
                    "median": float(np.median(arr)),
                    "iqr_lo": float(np.percentile(arr, 25)),
                    "iqr_hi": float(np.percentile(arr, 75)),
                    "reason": None,
                }
                records.append(rec)
                print(f"  {metric_name:8s} h={horizon:<4d} "
                      f"mean={rec['mean']:.3f} sd={rec['std']:.3f}")

    df = pd.DataFrame(records)
    df.to_csv(out_dir / "damage_robustness.csv", index=False)
    with open(out_dir / "damage_robustness.json", "w") as f:
        json.dump(records, f, indent=2)

    _rank_report(df)
    _plot(df, out_dir / "damage_robustness.png")
    print("\nSaved: damage_robustness.{csv,json,png}")


def _rank_report(df: pd.DataFrame) -> None:
    """Print Spearman rank correlations vs the reference cell (Hamming, h=30)."""
    from scipy.stats import spearmanr

    ref = (df[(df.metric == "hamming") & (df.horizon == 30)]
           .set_index("system")["mean"].dropna())
    print("\n" + "=" * 78)
    print("Rank agreement vs reference (Hamming, horizon=30)")
    print("=" * 78)
    for metric_name in METRICS:
        for horizon in HORIZONS:
            cell = (df[(df.metric == metric_name) & (df.horizon == horizon)]
                    .set_index("system")["mean"].dropna())
            common = ref.index.intersection(cell.index)
            if len(common) < 3:
                continue
            rho, _ = spearmanr(ref.loc[common], cell.loc[common])
            print(f"  {metric_name:8s} h={horizon:<4d} rho={rho:+.3f} "
                  f"(n={len(common)})")


def _plot(df: pd.DataFrame, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ham = df[df.metric == "hamming"].dropna(subset=["mean"])
    systems = (ham[ham.horizon == 30].sort_values("mean", ascending=False)
               ["system"].tolist())

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2))

    cmap = plt.get_cmap("viridis")
    for i, sysname in enumerate(systems):
        sub = ham[ham.system == sysname].sort_values("horizon")
        if sub.empty:
            continue
        ax1.plot(sub.horizon, sub["mean"], "-o", ms=4,
                 color=cmap(i / max(1, len(systems) - 1)),
                 label=sysname.replace("_", " "))
    ax1.set_xscale("log")
    ax1.set_xlabel("Horizon (steps, log scale)")
    ax1.set_ylabel("Damage-spreading fraction (Hamming)")
    ax1.set_title("(a) Damage vs. horizon", fontsize=11, loc="left")
    ax1.grid(alpha=0.3)
    ax1.legend(fontsize=6, ncol=2, loc="upper left")

    # Panel B: reference damage (Hamming, h=30) vs alignment-free JSD (h=30),
    # to show the two metrics rank systems consistently.
    ref = (df[(df.metric == "hamming") & (df.horizon == 30)]
           .set_index("system")["mean"])
    jsd = (df[(df.metric == "jsd") & (df.horizon == 30)]
           .set_index("system")["mean"])
    common = [s for s in ref.index if s in jsd.index
              and ref[s] == ref[s] and jsd[s] == jsd[s]]
    xs = [ref[s] for s in common]
    ys = [jsd[s] for s in common]
    ax2.scatter(xs, ys, s=55, color="#1f77b4", zorder=3)
    for s in common:
        ax2.annotate(s.replace("_", " "), (ref[s], jsd[s]),
                     textcoords="offset points", xytext=(5, 3), fontsize=7)
    ax2.set_xlabel("Damage (Hamming, positionwise)")
    ax2.set_ylabel("Damage (Jensen--Shannon, alignment-free)")
    ax2.set_title("(b) Positionwise vs. alignment-free metric",
                  fontsize=11, loc="left")
    ax2.grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    print(f"Saved: {path}")


if __name__ == "__main__":
    main()
