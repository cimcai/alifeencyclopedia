#!/usr/bin/env python3
"""Plot the cross-system complexity battery.

Two panels:
  (a) Dynamics plane: update activity vs damage-spreading fraction. These are
      the two dynamics-based, representation-light measures, and they separate
      ordered, critical, and chaotic systems.
  (b) Representation sensitivity: high-order entropy per system, which is
      dominated by how each system serializes its state (byte-level BFF at the
      top, grids near zero) rather than by intuitive "aliveness".
"""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA = Path("data/processed/complexity_measures/cross_system_measures.json")
OUT = Path("data/processed/complexity_measures/cross_system_measures.png")

with open(DATA) as f:
    rows = json.load(f)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.2))

# Panel A: activity vs damage spreading (only systems where damage is defined).
dyn = [r for r in rows if r["damage_spreading"] is not None]
xs = [r["activity"] for r in dyn]
ys = [r["damage_spreading"] for r in dyn]
ax1.scatter(xs, ys, s=70, color="#1f77b4", zorder=3)
for r in dyn:
    ax1.annotate(
        r["system"].replace("_", " "),
        (r["activity"], r["damage_spreading"]),
        textcoords="offset points", xytext=(6, 4), fontsize=8,
    )
ax1.set_xlabel("Update activity  (fraction of state changed / step)")
ax1.set_ylabel("Damage-spreading fraction")
ax1.set_title("(a) Dynamics plane", fontsize=11, loc="left")
ax1.grid(alpha=0.3)

# Panel B: HOE per system, colored by reliability.
order = sorted(rows, key=lambda r: r["hoe_bits_per_symbol"])
names = [r["system"].replace("_", " ") for r in order]
vals = [r["hoe_bits_per_symbol"] for r in order]
colors = ["#2ca02c" if r["hoe_reliable"] else "#d62728" for r in order]
ax2.barh(names, vals, color=colors)
ax2.axvline(0, color="k", lw=0.8)
ax2.set_xlabel("High-order entropy (bits/symbol)")
ax2.set_title("(b) Representation sensitivity of HOE", fontsize=11, loc="left")
ax2.grid(alpha=0.3, axis="x")
from matplotlib.patches import Patch

handles = [Patch(color="#2ca02c", label="reliable (n \u2265 48 symbols)")]
if any(not r["hoe_reliable"] for r in order):
    handles.append(Patch(color="#d62728", label="unreliable (short input)"))
ax2.legend(handles=handles, fontsize=8, loc="lower right")

fig.tight_layout()
fig.savefig(OUT, dpi=160, bbox_inches="tight")
print(f"Saved: {OUT}")
