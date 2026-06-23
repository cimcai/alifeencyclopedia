#!/usr/bin/env python3
"""Run the five-family complexity battery across every implemented system.

Emits a tidy systems x measures table as CSV + JSON. Numbers are real outputs of
the measures in ``analysis/metrics/complexity_measures.py``; anything that could
not be computed for a given system is recorded as ``null`` / "N/A" with a reason
rather than fabricated.

Usage:
    python scripts/experiments/cross_system_measures.py
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import pandas as pd

from analysis.metrics.complexity_measures import measure_system

# Reuse the canonical registry so the battery stays in sync with the rest of the
# repo (same classes, same default configs).
from generate_all_metrics_data import SIMULATIONS

# Systems excluded from the battery for now. Xenobots' default state is far below
# the compression-reliability floor (n=35 symbols), so its information measures
# are artifacts rather than signals; we drop it pending a higher-resolution
# morphology snapshot.
EXCLUDE = {"xenobots"}


def main() -> None:
    out_dir = Path("data/processed/complexity_measures")
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    print("=" * 78)
    print("Cross-system complexity battery (5 families)")
    print("=" * 78)
    for name, (sim_class, config) in SIMULATIONS.items():
        if name in EXCLUDE:
            print(f"\n[{name}] excluded")
            continue
        print(f"\n[{name}] ...", flush=True)
        result = measure_system(name, sim_class, config, replicates=5)
        row = result.as_row()
        rows.append(row)
        ds = row["damage_spreading"]
        ds_str = f"{ds:.3f}" if ds is not None else f"N/A ({row['damage_spreading_note']})"
        act = row["activity"]
        act_str = f"{act:.3f}" if act is not None else "N/A"
        print(
            f"  HOE={row['hoe_bits_per_symbol']:.3f} (reliable={row['hoe_reliable']}) | "
            f"assembly_density={row['assembly_density']:.4f} | "
            f"damage={ds_str} | activity={act_str} | "
            f"kgram_div={row['effective_kgram_diversity']:.2f}"
        )

    df = pd.DataFrame(rows)
    csv_path = out_dir / "cross_system_measures.csv"
    json_path = out_dir / "cross_system_measures.json"
    df.to_csv(csv_path, index=False)
    with open(json_path, "w") as f:
        json.dump(rows, f, indent=2)

    print("\n" + "=" * 78)
    print(f"Saved: {csv_path}")
    print(f"Saved: {json_path}")
    print("=" * 78)


if __name__ == "__main__":
    main()
