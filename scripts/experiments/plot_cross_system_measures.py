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
es = [r.get("damage_spreading_std") or 0.0 for r in dyn]
ax1.errorbar(xs, ys, yerr=es, fmt="o", ms=7, color="#1f77b4",
             ecolor="#9bbcd6", elinewidth=1.2, capsize=2, zorder=3)
# Label only the points that are well separated in the main view; the crowded
# near-origin cluster is labelled in the inset instead.
main_labels = {"stringmol", "rule30", "rule110", "conway_3d",
               "wireworld", "genetic_algorithm"}
for r in dyn:
    if r["system"] in main_labels:
        ax1.annotate(r["system"].replace("_", " "),
                     (r["activity"], r["damage_spreading"]),
                     textcoords="offset points", xytext=(6, 4), fontsize=8)
ax1.set_xlabel("Update activity  (fraction of state changed / step)")
ax1.set_ylabel("Damage-spreading fraction")
ax1.set_title("(a) Dynamics plane", fontsize=11, loc="left")
ax1.grid(alpha=0.3)
ax1.set_ylim(-0.03, 0.85)

# Zoomed inset (upper-right empty area) over the crowded near-origin cluster.
axin = ax1.inset_axes([0.45, 0.42, 0.52, 0.55])
axin.errorbar(xs, ys, yerr=es, fmt="o", ms=6, color="#1f77b4",
              ecolor="#9bbcd6", elinewidth=1.0, capsize=2, zorder=3)
# Per-system label offsets so the near-zero points stay legible.
offsets = {
    "langton_loops": (5, 6), "lenia": (5, -10), "bff_forth": (5, -3),
    "bff_brainfuck": (6, 3), "tierra": (6, 3), "avida": (6, 3),
    "conway_2d": (6, 3),
}
for r in dyn:
    if r["system"] in offsets:
        axin.annotate(r["system"].replace("_", " "),
                      (r["activity"], r["damage_spreading"]),
                      textcoords="offset points", xytext=offsets[r["system"]],
                      fontsize=7)
axin.set_xlim(-0.01, 0.20)
axin.set_ylim(-0.01, 0.13)
axin.grid(alpha=0.3)
axin.tick_params(labelsize=7)
axin.set_title("near-origin detail", fontsize=7.5, loc="left", pad=2)
ax1.indicate_inset_zoom(axin, edgecolor="gray")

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

# All plotted systems clear the n>=48 reliability floor; the legend records that
# the floor is enforced (Xenobots was excluded for failing it, n=35), and flags any
# unreliable bar in red should one appear.
handles = [Patch(color="#2ca02c", label="clears reliability floor (n \u2265 48)")]
if any(not r["hoe_reliable"] for r in order):
    handles.append(Patch(color="#d62728", label="below floor (unreliable)"))
ax2.legend(handles=handles, fontsize=8, loc="lower right")

fig.tight_layout()
fig.savefig(OUT, dpi=160, bbox_inches="tight")
print(f"Saved: {OUT}")
