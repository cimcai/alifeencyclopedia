#!/usr/bin/env python3
"""Generate the curated per-system figure plates for the ALife encyclopedia monograph.

Two jobs:

1. Render proper *space-time* diagrams for the elementary 1D cellular automata
   (Rule 30, Rule 110). The default per-system snapshot plots a single 1D row,
   which is uninformative; the canonical view stacks successive rows so time
   flows downward. We render both the iconic single-seed run and the random-seed
   run used by the battery.

2. Copy a curated selection of the already-generated 2D/agent snapshots
   (``data/processed/snapshots/*.png``) into a *tracked* figures directory so the
   monograph is self-contained (those snapshots are otherwise gitignored).

Output: ``docs/encyclopedia_figures/<system>.png``.
"""

import sys
import shutil
from pathlib import Path

sys.path.insert(0, ".")

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

from simulations.cellular_automata import Rule30, Rule110, LangtonLoops
from simulations.random_boolean_networks import RandomBooleanNetwork
from analysis.metrics.complexity_measures import damage_spreading

OUT = Path("docs/encyclopedia_figures")
SNAP = Path("data/processed/snapshots")


def _spacetime(sim_class, width, steps, seed_mode):
    """Return a (steps x width) binary space-time array."""
    if seed_mode == "single":
        init = np.zeros(width, dtype=np.uint8)
        init[width // 2] = 1
        sim = sim_class(config={"width": width, "initial_state": init, "boundary": "wrap"})
    else:
        rng = np.random.default_rng(12345)
        init = (rng.random(width) < 0.5).astype(np.uint8)
        sim = sim_class(config={"width": width, "initial_state": init, "boundary": "wrap"})
    rows = [sim.get_state()]
    for _ in range(steps - 1):
        sim.step()
        rows.append(sim.get_state())
    return np.array(rows)


def render_spacetime(name, sim_class):
    width, steps = 301, 200
    single = _spacetime(sim_class, width, steps, "single")
    rand = _spacetime(sim_class, width, steps, "random")

    fig, axes = plt.subplots(1, 2, figsize=(8, 4.2))
    for ax, grid, sub in (
        (axes[0], single, "single-cell seed"),
        (axes[1], rand, "random seed"),
    ):
        ax.imshow(grid, cmap="binary", interpolation="nearest", aspect="auto")
        ax.set_title(sub, fontsize=11)
        ax.set_xlabel("cell")
        ax.set_ylabel("time step")
        ax.set_xticks([])
    fig.suptitle(name, fontsize=13, weight="bold")
    fig.tight_layout()
    path = OUT / f"{name.lower().replace(' ', '')}.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  wrote {path}")


def render_langton():
    """Render the full-table Langton's Loops colony (8-state colours)."""
    # Wikipedia state colours: 0 black,1 blue,2 red,3 green,4 yellow,5 magenta,
    # 6 white,7 cyan.
    cmap = ListedColormap(
        ["black", "blue", "red", "green", "yellow", "magenta", "white", "cyan"]
    )
    sim = LangtonLoops(config={"width": 100, "height": 100})
    sim.run(steps=200, collect_metrics=False)
    fig, ax = plt.subplots(figsize=(5, 5))
    ax.imshow(sim.get_state(), cmap=cmap, vmin=0, vmax=7, interpolation="nearest")
    ax.set_title("Langton's Loops (t = 200)", fontsize=12)
    ax.axis("off")
    fig.tight_layout()
    path = OUT / "langton_loops.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  wrote {path}")


def render_rbn():
    """Render the RBN plate: a state space-time raster and the Derrida
    order->chaos damage-spreading transition versus in-degree K."""
    # Left: node-state space-time for the default critical (K=2) network.
    np.random.seed(12345)
    sim = RandomBooleanNetwork(config={"n": 256, "k": 2})
    rows = [sim.get_state()]
    for _ in range(199):
        sim.step()
        rows.append(sim.get_state())
    spacetime = np.array(rows)

    # Right: mean damage spreading (+/- std) as a function of K.
    ks = [1, 2, 3, 4, 5]
    means, stds = [], []
    for k in ks:
        d = damage_spreading(
            RandomBooleanNetwork, {"n": 256, "k": k},
            burn_in=5, horizon=30, replicates=10, base_seed=12345,
        )
        means.append(d.get("damage_spreading") or 0.0)
        stds.append(d.get("damage_spreading_std") or 0.0)

    fig, axes = plt.subplots(1, 2, figsize=(8.4, 4.2))
    axes[0].imshow(spacetime, cmap="binary", interpolation="nearest", aspect="auto")
    axes[0].set_title("state space-time (K=2, critical)", fontsize=11)
    axes[0].set_xlabel("node")
    axes[0].set_ylabel("time step")
    axes[0].set_xticks([])

    axes[1].errorbar(ks, means, yerr=stds, marker="o", capsize=3, color="#b5322f")
    axes[1].axvline(2, ls="--", lw=1, color="0.5")
    axes[1].set_title("damage spreading vs. in-degree", fontsize=11)
    axes[1].set_xlabel("in-degree $K$")
    axes[1].set_ylabel("damage fraction")
    axes[1].set_xticks(ks)
    axes[1].margins(x=0.08)
    axes[1].annotate("critical", xy=(2, means[1]), xytext=(2.4, 0.18),
                     fontsize=9, color="0.4")

    fig.suptitle("Random Boolean Network (Kauffman NK)", fontsize=13, weight="bold")
    fig.tight_layout()
    path = OUT / "rbn.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  wrote {path}")


# system -> source snapshot filename (curated by hand for visual quality)
CURATED = {
    "conway_2d": "conway_2d_step500.png",
    "conway_3d": "conway_3d_step50.png",
    "wireworld": "wireworld_step500.png",
    "boids": "boids_step500.png",
    "genetic_algorithm": "genetic_algorithm_step500.png",
    "tierra": "tierra_step500.png",
    "lenia": "lenia_step500.png",
    "stringmol": "stringmol_step50.png",
    "avida": "avida_step500.png",
    "xenobots": "xenobots_step50.png",
    "bff_brainfuck": "bff_brainfuck_step500.png",
    "bff_forth": "bff_forth_step500.png",
}


def copy_curated():
    for name, fname in CURATED.items():
        src = SNAP / fname
        if not src.exists():
            # fall back to the step50 version if the step500 has not been made
            alt = SNAP / fname.replace("_step500", "_step50")
            if alt.exists():
                src = alt
            else:
                print(f"  MISSING {src}")
                continue
        dst = OUT / f"{name}.png"
        shutil.copy(src, dst)
        print(f"  copied {src.name} -> {dst.name}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    print("Rendering 1D CA space-time diagrams...")
    render_spacetime("Rule 30", Rule30)
    render_spacetime("Rule 110", Rule110)
    print("Rendering Langton's Loops colony...")
    render_langton()
    print("Rendering Random Boolean Network plate...")
    render_rbn()
    print("Copying curated 2D/agent snapshots...")
    copy_curated()
    print("Done.")


if __name__ == "__main__":
    main()
