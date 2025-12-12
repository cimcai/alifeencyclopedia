# Citations

This document provides key citations for each class of artificial life simulation implemented in this project.

## Conway's Game of Life

**Conway, J. H.** (1970). The game of life. *Scientific American*, 223(4), 4-12.

## Cellular Automata

### Rule 30

**Wolfram, S.** (2002). *A New Kind of Science*. Wolfram Media.

### Rule 110

**Wolfram, S.** (2002). *A New Kind of Science*. Wolfram Media.

### Langton's Loops

**Langton, C. G.** (1984). Self-reproduction in cellular automata. *Physica D: Nonlinear Phenomena*, 10(1-2), 135-144.

### Wireworld

**Silverman, B.** (1987). Wireworld. *Scientific American*, 256(3), 14-20.

## Lenia

**Chan, B. W.-C.** (2019). Lenia - Biology of Artificial Life. *Complex Systems*, 28(3), 251-286.  
DOI: [10.25088/ComplexSystems.28.3.251](https://doi.org/10.25088/ComplexSystems.28.3.251)

## Boids

**Reynolds, C. W.** (1987). Flocks, herds and schools: A distributed behavioral model. *ACM SIGGRAPH Computer Graphics*, 21(4), 25-34.  
DOI: [10.1145/37402.37406](https://doi.org/10.1145/37402.37406)

## Genetic Algorithms

**Holland, J. H.** (1975). *Adaptation in Natural and Artificial Systems: An Introductory Analysis with Applications to Biology, Control, and Artificial Intelligence*. University of Michigan Press.

## Tierra

**Ray, T. S.** (1991). An approach to the synthesis of life. In C. G. Langton, C. Taylor, J. D. Farmer, & S. Rasmussen (Eds.), *Artificial Life II* (pp. 371-408). Addison-Wesley.

## Avida

**Ofria, C., & Wilke, C. O.** (2004). Avida: A software platform for research in computational evolutionary biology. *Artificial Life*, 10(2), 191-229.  
DOI: [10.1162/106454604773563612](https://doi.org/10.1162/106454604773563612)

## Stringmol

**Hutton, T. J.** (2017). Stringmol: A string-based chemistry for artificial life. In *Proceedings of the European Conference on Artificial Life* (pp. 1-8). MIT Press.

## BFF (BrainFuck Forever)

**Agüera y Arcas, B., Alakuijala, J., Evans, J., Laurie, B., Mordvintsev, A., Niklasson, E., Randazzo, E., & Versari, L.** (2024). Computational Life: How Well-formed, Self-replicating Programs Emerge from Simple Interaction. arXiv:2406.19108  
DOI: [10.48550/arXiv.2406.19108](https://doi.org/10.48550/arXiv.2406.19108)  
Paper: [https://arxiv.org/abs/2406.19108](https://arxiv.org/abs/2406.19108)

See `docs/bff_references.md` for detailed specification.

**NOTE**: BFF uses an **extended Brainfuck variant** where data and instructions are the same tape (self-modifying). Programs are initialized from uniform random bytes (0-255), not just Brainfuck instructions. Our implementation matches the paper's specification.

## Xenobots

**Kriegman, S., Blackiston, D., Levin, M., & Bongard, J.** (2020). A scalable pipeline for designing reconfigurable organisms. *Proceedings of the National Academy of Sciences*, 117(4), 1853-1859.  
DOI: [10.1073/pnas.1910837117](https://doi.org/10.1073/pnas.1910837117)

**NOTE**: Our implementation is a simplified conceptual simulation and does NOT accurately model the biological mechanisms from the paper. See `docs/xenobots_references.md` for details on what's from the source material vs simplified.
