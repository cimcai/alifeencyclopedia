#!/usr/bin/env python3
"""Generate hero assets for the README / social preview.

Outputs (into ``docs/assets/``):
  - ``alife_summary.gif``   a single looping GIF summarizing the repo + research
  - ``langton_loops.gif``   an animated replicating Langton's Loops colony
  - ``system_montage.png``  a labelled grid of every catalogued system

Usage:
    python scripts/experiments/make_readme_assets.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.image import imread
from PIL import Image

from simulations.cellular_automata import LangtonLoops, Rule30, Rule110
from simulations.conway import Conway2D
from simulations.lenia import Lenia
from simulations.random_boolean_networks import RandomBooleanNetwork

OUT = Path("docs/assets")
OUT.mkdir(parents=True, exist_ok=True)

# Wikipedia state colours: 0 black,1 blue,2 red,3 green,4 yellow,5 magenta,
# 6 white,7 cyan.
PALETTE = np.array(
    [
        [0, 0, 0],
        [0, 0, 255],
        [255, 0, 0],
        [0, 200, 0],
        [255, 255, 0],
        [255, 0, 255],
        [255, 255, 255],
        [0, 255, 255],
    ],
    dtype=np.uint8,
)


def make_langton_gif(steps=260, every=2, upscale=6, fps=20):
    """Run the full-table Langton loop and save an animated GIF of the colony."""
    sim = LangtonLoops(config={"width": 90, "height": 90})
    frames = [sim.get_state().copy()]
    for t in range(1, steps + 1):
        sim.step()
        if t % every == 0:
            frames.append(sim.get_state().copy())

    # Fixed crop window: bounding box of activity in the final frame + margin,
    # so the colony stays centred and large without the view jumping.
    last = frames[-1]
    ys, xs = np.nonzero(last)
    pad = 4
    y0, y1 = max(ys.min() - pad, 0), min(ys.max() + pad + 1, last.shape[0])
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, last.shape[1])

    imgs = []
    for f in frames:
        crop = f[y0:y1, x0:x1]
        rgb = PALETTE[crop]  # (h, w, 3)
        img = Image.fromarray(rgb, mode="RGB")
        img = img.resize(
            (crop.shape[1] * upscale, crop.shape[0] * upscale), Image.NEAREST
        )
        imgs.append(img)

    path = OUT / "langton_loops.gif"
    duration = int(1000 / fps)
    imgs[0].save(
        path,
        save_all=True,
        append_images=imgs[1:],
        duration=duration,
        loop=0,
        optimize=True,
    )
    print(f"  wrote {path}  ({len(imgs)} frames, {imgs[0].size} px)")


def _fig_to_rgb(fig):
    """Rasterize a Matplotlib figure to an (H, W, 3) uint8 array."""
    fig.canvas.draw()
    w, h = fig.canvas.get_width_height()
    buf = np.frombuffer(fig.canvas.buffer_rgba(), dtype=np.uint8).reshape(h, w, 4)
    return buf[..., :3].copy()


_LANGTON_CMAP = ListedColormap(PALETTE / 255.0)


def _collect_summary_scene_a(na):
    """Precompute ``na`` frames for each living system shown in the montage scene.

    Returns a list of ``(title, cmap, vmin, vmax, frames)`` panels, each with
    exactly ``na`` 2-D arrays, so the montage animates in lock-step.
    """
    panels = []

    # Conway's Game of Life (2D): the canonical cellular automaton.
    np.random.seed(0)
    conway = Conway2D(config={"width": 60, "height": 60, "density": 0.3})
    conway_frames = [conway.get_state().copy()]
    for _ in range(na - 1):
        conway.step()
        conway_frames.append(conway.get_state().copy())
    panels.append(("Conway's Life", "binary", 0, 1, conway_frames))

    # Rule 30: a growing single-seed space-time triangle.
    def growing_spacetime(sim_class):
        width = 121
        init = np.zeros(width, dtype=np.uint8)
        init[width // 2] = 1
        sim = sim_class(config={"width": width, "initial_state": init, "boundary": "wrap"})
        rows = [sim.get_state().copy()]
        for _ in range(na - 1):
            sim.step()
            rows.append(sim.get_state().copy())
        full = np.array(rows)
        frames = []
        for i in range(na):
            g = np.zeros_like(full)
            g[: i + 1] = full[: i + 1]
            frames.append(g)
        return frames

    panels.append(("Rule 30", "binary", 0, 1, growing_spacetime(Rule30)))
    panels.append(("Rule 110", "binary", 0, 1, growing_spacetime(Rule110)))

    # Lenia: a continuous, lifelike field (burn in so it is organized).
    np.random.seed(1)
    lenia = Lenia(config={"width": 64, "height": 64})
    lenia.run(steps=40, collect_metrics=False)
    lenia_frames = [np.asarray(lenia.get_state(), dtype=float).copy()]
    for _ in range(na - 1):
        lenia.step()
        lenia_frames.append(np.asarray(lenia.get_state(), dtype=float).copy())
    panels.append(("Lenia", "magma", 0.0, 1.0, lenia_frames))

    # Langton's Loops: genuine self-replication (sampled from a longer run).
    np.random.seed(2)
    langton = LangtonLoops(config={"width": 90, "height": 90})
    raw = [langton.get_state().copy()]
    total = na * 7
    for _ in range(total):
        langton.step()
        raw.append(langton.get_state().copy())
    idx = np.linspace(0, len(raw) - 1, na).astype(int)
    langton_frames = [raw[i][12:78, 12:78] for i in idx]
    panels.append(("Langton's Loops", _LANGTON_CMAP, 0, 7, langton_frames))

    # Random Boolean Network: the graph automaton, states on a 16x16 lattice.
    np.random.seed(3)
    rbn = RandomBooleanNetwork(config={"n": 256, "k": 2})
    rbn_frames = [rbn.get_state().copy().reshape(16, 16)]
    for _ in range(na - 1):
        rbn.step()
        rbn_frames.append(rbn.get_state().copy().reshape(16, 16))
    panels.append(("Random Boolean Net", "binary", 0, 1, rbn_frames))

    return panels


def make_summary_gif(na=26, fps=11, scene_b_seconds=3.0, scale=1.0):
    """A single looping GIF that summarizes the repo and the research.

    Scene A: a montage of living systems animating in lock-step (the catalogue).
    Scene B: the research punchline -- the two-kinds-of-complexity result figure.
    """
    panels = _collect_summary_scene_a(na)

    imgs, durations = [], []
    frame_ms = int(1000 / fps)

    # --- Scene A: animated montage -------------------------------------------
    for i in range(na):
        fig, axes = plt.subplots(2, 3, figsize=(9.0, 6.2))
        fig.patch.set_facecolor("white")
        axes = axes.ravel()
        for ax, (title, cmap, vmin, vmax, frames) in zip(axes, panels):
            ax.imshow(frames[i], cmap=cmap, vmin=vmin, vmax=vmax,
                      interpolation="nearest", aspect="equal")
            ax.set_title(title, fontsize=11)
            ax.axis("off")
        fig.suptitle("An Encyclopedia of Artificial Life Systems",
                     fontsize=16, fontweight="bold", y=0.985)
        fig.text(0.5, 0.025,
                 "16 faithful systems \u00b7 one shared interface \u00b7 one measurement battery",
                 ha="center", fontsize=11, color="0.3")
        fig.tight_layout(rect=[0, 0.05, 1, 0.95])
        imgs.append(Image.fromarray(_fig_to_rgb(fig)))
        durations.append(frame_ms)
        plt.close(fig)

    # --- Scene B: the research punchline -------------------------------------
    result_png = Path("data/processed/complexity_measures/cross_system_measures.png")
    fig = plt.figure(figsize=(9.0, 6.2))
    fig.patch.set_facecolor("white")
    fig.suptitle("The finding: two kinds of complexity measure",
                 fontsize=16, fontweight="bold", y=0.97)
    ax = fig.add_axes([0.04, 0.12, 0.92, 0.74])
    ax.axis("off")
    if result_png.exists():
        ax.imshow(imread(str(result_png)))
    fig.text(0.5, 0.045,
             "Dynamics-based measures rank behavior (encoding-independent); "
             "representation-based measures rank the encoding.",
             ha="center", fontsize=10.5, color="0.3")
    result_img = Image.fromarray(_fig_to_rgb(fig))
    plt.close(fig)

    # Hold the result for a few seconds, with a short fade-in from the montage.
    n_hold = max(1, int(scene_b_seconds * fps))
    for _ in range(n_hold):
        imgs.append(result_img)
        durations.append(frame_ms)
    durations[-1] = 400  # brief extra pause before the loop restarts

    if scale != 1.0:
        imgs = [im.resize((int(im.width * scale), int(im.height * scale)),
                          Image.LANCZOS) for im in imgs]

    path = OUT / "alife_summary.gif"
    imgs[0].save(path, save_all=True, append_images=imgs[1:],
                 duration=durations, loop=0, optimize=True)
    size_mb = path.stat().st_size / 1e6
    print(f"  wrote {path}  ({len(imgs)} frames, {imgs[0].size} px, {size_mb:.1f} MB)")


# system -> (figure filename, display title), in narrative order
MONTAGE = [
    ("conway_2d.png", "Conway 2D"),
    ("conway_3d.png", "Conway 3D"),
    ("rule30.png", "Rule 30"),
    ("rule110.png", "Rule 110"),
    ("langton_loops.png", "Langton's Loops"),
    ("wireworld.png", "Wireworld"),
    ("rbn.png", "Random Boolean Network"),
    ("lenia.png", "Lenia"),
    ("boids.png", "Boids"),
    ("genetic_algorithm.png", "Genetic Algorithm"),
    ("tierra.png", "Tierra"),
    ("avida.png", "Avida"),
    ("stringmol.png", "Stringmol"),
    ("bff_brainfuck.png", "BFF (Brainfuck)"),
    ("bff_forth.png", "BFF (Forth)"),
    ("xenobots.png", "Xenobots"),
]


def make_montage(cols=5):
    src = Path("docs/encyclopedia_figures")
    rows = (len(MONTAGE) + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 2.4, rows * 2.4))
    axes = np.atleast_1d(axes).ravel()
    for ax, (fname, title) in zip(axes, MONTAGE):
        p = src / fname
        if p.exists():
            ax.imshow(imread(str(p)))
        ax.set_title(title, fontsize=10)
        ax.axis("off")
    for ax in axes[len(MONTAGE):]:
        ax.axis("off")
    fig.suptitle(
        "An Encyclopedia of Artificial Life Systems", fontsize=15, fontweight="bold"
    )
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    path = OUT / "system_montage.png"
    fig.savefig(path, dpi=130, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  wrote {path}")


if __name__ == "__main__":
    print("Rendering summary GIF...")
    make_summary_gif()
    print("Rendering Langton's Loops GIF...")
    make_langton_gif()
    print("Rendering system montage...")
    make_montage()
    print("Done.")
