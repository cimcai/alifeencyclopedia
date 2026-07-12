# arXiv submission package — *Measures of Emergent Complexity in Artificial Life*

This directory contains an arXiv-ready, self-contained build of the survey paper.

## What to upload

Upload **`measures_of_complexity_arxiv.tar.gz`** on the arXiv submission page
("Start a new submission" → upload file). It contains only what arXiv needs:

```
measures_of_complexity.tex     # main source (self-contained, inline bibliography)
figures/cross_system_measures.png
figures/battery_heatmap.png
figures/damage_robustness.png
```

Notes on the build:
- `\pdfoutput=1` is set in the source so arXiv compiles with **pdflatex** (the
  figures are PNG).
- The bibliography is an inline `thebibliography` environment — there is **no**
  `.bib`/`.bbl` to include and BibTeX does not need to run.
- All packages used (`graphicx`, `amsmath`, `amssymb`, `booktabs`, `array`,
  `float`, `caption`, `xcolor`, `geometry`, `fancyhdr`, `hyperref`, `microtype`,
  `lmodern`) are in arXiv's TeX Live, so no style files are bundled.
- Do **not** upload the compiled `.pdf`; arXiv rebuilds from source. (The local
  `.pdf`/`.aux`/`.log` are git-ignored and not part of the tarball.)

To regenerate the tarball after editing the source:

```bash
cd docs/arxiv/measures_of_complexity
COPYFILE_DISABLE=1 tar -czf ../measures_of_complexity_arxiv.tar.gz measures_of_complexity.tex figures/
```

## Suggested categories

- **Primary:** `nlin.AO` (Adaptation and Self-Organizing Systems) — the traditional
  home for artificial-life / complexity work.
- **Cross-list:** `cs.NE` (Neural and Evolutionary Computing) and `nlin.CG`
  (Cellular Automata and Lattice Gases).
- Optional further cross-list if you want reach into information theory:
  `cs.IT` (given the entropy / Landauer content).

## Title

Measures of Emergent Complexity in Artificial Life: A Critical Empirical Guide
(A Five-Family Battery Across Thirteen Systems)

## Abstract (plain text for the arXiv form)

Artificial life offers no shortage of proposed measures of "emergent complexity,"
but the measures are rarely evaluated side by side on the same systems, and it is
rarely made explicit which numbers reflect genuine dynamics and which are artifacts
of how a system happens to be serialized. We take a single, faithfulness-checked
repository of thirteen artificial-life systems -- cellular automata (Conway 2D/3D,
Rule 30, Rule 110, Langton's Loops, Wireworld), a continuous automaton (Lenia), and
evolutionary and virtual-machine systems (genetic algorithms, Tierra, Avida,
Stringmol, BFF in Brainfuck and Forth) -- and run a deliberately heterogeneous
battery of five complexity measures drawn from five different intellectual
traditions: (1) information-theoretic high-order entropy, (2) an assembly-index-style
construction cost approximated by Lempel-Ziv parsing, (3) Derrida-style damage
spreading, (4) the Landauer erasure floor implied by update activity, and (5) an
effective k-gram diversity. We report the full 13x5 table of real measurements. Our
central finding is methodological: the two dynamics-based measures (damage spreading
and activity) produce a clean, representation-light ordering of systems from frozen
through critical to chaotic, whereas the three representation-sensitive measures
(high-order entropy, assembly density, k-gram diversity) are dominated by
serialization choices and state size, so that byte-level virtual machines dwarf grid
automata for reasons that have nothing to do with their dynamics. We argue that
cross-system complexity claims in artificial life should be built on
perturbation-based dynamical measures, with information- and construction-based
measures reported only as within-representation comparisons and always with an
explicit reliability floor. We release the measure battery and harness so the table
can be regenerated and extended.

## Before you submit — checklist

- [ ] You have arXiv submission rights (first-time submitters may need endorsement
      in `nlin.AO`; an existing arXiv author can endorse you).
- [ ] Author/affiliation on the form: Joel Dietz, California Institute of Machine
      Consciousness.
- [ ] Add a comment line if desired (e.g. "13 pages, 3 figures; code and data:
      https://github.com/cimcai/alifeencyclopedia").
- [ ] License: choose one on the arXiv form (arXiv's default non-exclusive license,
      or CC BY 4.0 for maximum reuse).
- [ ] After it posts, add the arXiv ID/DOI to the repository README and
      `CITATION.cff`.
