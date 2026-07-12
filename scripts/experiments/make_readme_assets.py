#!/usr/bin/env python3
"""Generate hero assets for the README / social preview.

Outputs (into ``docs/assets/``):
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
from matplotlib.image import imread
from PIL import Image

from simulations.cellular_automata import LangtonLoops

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


# system -> (figure filename, display title), in narrative order
MONTAGE = [
    ("conway_2d.png", "Conway 2D"),
    ("conway_3d.png", "Conway 3D"),
    ("rule30.png", "Rule 30"),
    ("rule110.png", "Rule 110"),
    ("langton_loops.png", "Langton's Loops"),
    ("wireworld.png", "Wireworld"),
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
    print("Rendering Langton's Loops GIF...")
    make_langton_gif()
    print("Rendering system montage...")
    make_montage()
    print("Done.")
