#!/usr/bin/env python3
"""Compact 13x5 heatmap of the full complexity battery.

Each of the five families lives on a wildly different scale (HOE in bits/symbol,
diversity in the thousands, damage in [0,1]), so a raw heatmap would be
unreadable. We therefore colour each column by its within-column z-score -- i.e.
how each system ranks *within a given measure* -- while annotating every cell
with its real value. This makes the paper's central point visible at a glance:
the dynamics columns (damage, activity) and the representation-sensitive columns
(HOE, assembly, diversity) light up different systems.

Usage:
    python scripts/experiments/plot_battery_heatmap.py
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

DATA = Path("data/processed/complexity_measures/cross_system_measures.json")
OUT = Path("data/processed/complexity_measures/battery_heatmap.png")

# (json key, column label, value format)
COLUMNS = [
    ("hoe_bits_per_symbol", "HOE\n(bits/sym)", "{:.2f}"),
    ("assembly_density", "Assembly\n(LZ dens.)", "{:.2f}"),
    ("effective_kgram_diversity", "Diversity\n(eff. 4-grams)", "{:.0f}"),
    ("damage_spreading", "Damage\n(fraction)", "{:.3f}"),
    ("activity", "Activity\n(frac./step)", "{:.2f}"),
]
# Group the columns so the two families are visually separated.
FAMILY_SPANS = [("representation-sensitive", 0, 3), ("dynamics-based", 3, 5)]


def main() -> None:
    with open(DATA) as f:
        rows = json.load(f)
    # Order systems by damage spreading (the paper's headline axis), high to low.
    rows = sorted(rows, key=lambda r: (r.get("damage_spreading") or -1), reverse=True)
    systems = [r["system"].replace("_", " ") for r in rows]

    raw = np.full((len(rows), len(COLUMNS)), np.nan)
    for i, r in enumerate(rows):
        for j, (key, _, _) in enumerate(COLUMNS):
            v = r.get(key)
            if v is not None and v == v:
                raw[i, j] = v

    # Per-column z-score for colour only (annotations use raw values).
    z = np.full_like(raw, np.nan)
    for j in range(raw.shape[1]):
        col = raw[:, j]
        mask = ~np.isnan(col)
        mu, sd = col[mask].mean(), col[mask].std()
        if sd > 0:
            z[mask, j] = (col[mask] - mu) / sd
        else:
            z[mask, j] = 0.0

    fig, ax = plt.subplots(figsize=(8.2, 7.0))
    im = ax.imshow(z, aspect="auto", cmap="RdYlBu_r", vmin=-2, vmax=2)

    ax.set_xticks(range(len(COLUMNS)))
    ax.set_xticklabels([c[1] for c in COLUMNS], fontsize=9)
    ax.set_yticks(range(len(systems)))
    ax.set_yticklabels(systems, fontsize=9)
    ax.tick_params(top=True, bottom=False, labeltop=True, labelbottom=False)

    for i in range(len(systems)):
        for j, (_, _, fmt) in enumerate(COLUMNS):
            if np.isnan(raw[i, j]):
                txt = "N/A"
            else:
                txt = fmt.format(raw[i, j])
            zc = z[i, j]
            colour = "white" if (not np.isnan(zc) and abs(zc) > 1.3) else "black"
            ax.text(j, i, txt, ha="center", va="center", fontsize=7.5, color=colour)

    # Divider + family brackets between representation-sensitive and dynamics cols.
    ax.axvline(2.5, color="black", lw=2)
    for label, lo, hi in FAMILY_SPANS:
        ax.text((lo + hi - 1) / 2.0, len(systems) - 0.3, label,
                ha="center", va="top", fontsize=9, style="italic")

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("within-measure z-score (colour only)", fontsize=8)
    cbar.ax.tick_params(labelsize=7)

    ax.set_title("Five-family complexity battery across thirteen systems\n"
                 "(cells show real values; colour = rank within each column)",
                 fontsize=10, pad=28)
    fig.tight_layout()
    fig.savefig(OUT, dpi=150, bbox_inches="tight")
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    main()
