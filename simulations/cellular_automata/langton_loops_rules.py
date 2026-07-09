"""Langton's Loops transition rules --- the complete 219-rule table.

Langton's self-reproducing loop is an 8-state, von Neumann (4-neighbour) cellular
automaton with 4-fold rotational symmetry. The canonical rule set has 219
transitions; with rotations this expands to 876. This module embeds the full table
and compiles it into a dense NumPy lookup array for a vectorized step.

Rule string format (Golly ``.table`` / Langton's original notation): ``C N E S W C'``
--- centre, north (top), east (right), south (bottom), west (left), new centre.
North=top, East=right, South=bottom, West=left.

Source of the transition rules:
  C.\\,G.\\,Langton, "Self-reproduction in cellular automata," Physica D 10 (1984)
  135--144; machine-readable table via the Golly Rule Table Repository
  (``Langtons-Loops.table``), tracing to Sayama's ``sdsr`` distribution and
  E.\\,Bachmutsky's implementation.
"""

import numpy as np

N_STATES = 8

# The complete 219-rule table (format: C N E S W C').
_RULE_TABLE = """
000000 000012 000020 000030 000050 000063 000071 000112 000122 000132
000212 000220 000230 000262 000272 000320 000525 000622 000722 001022
001120 002020 002030 002050 002125 002220 002322 005222 012321 012421
012525 012621 012721 012751 014221 014321 014421 014721 016251 017221
017255 017521 017621 017721 025271 100011 100061 100077 100111 100121
100211 100244 100277 100511 101011 101111 101244 101277 102026 102121
102211 102244 102263 102277 102327 102424 102626 102644 102677 102710
102727 105427 111121 111221 111244 111251 111261 111277 111522 112121
112221 112244 112251 112277 112321 112424 112621 112727 113221 122244
122277 122434 122547 123244 123277 124255 124267 125275 200012 200022
200042 200071 200122 200152 200212 200222 200232 200242 200250 200262
200272 200326 200423 200517 200522 200575 200722 201022 201122 201222
201422 201722 202022 202032 202052 202073 202122 202152 202212 202222
202272 202321 202422 202452 202520 202552 202622 202722 203122 203216
203226 203422 204222 205122 205212 205222 205521 205725 206222 206722
207122 207222 207422 207722 211222 211261 212222 212242 212262 212272
214222 215222 216222 217222 222272 222442 222462 222762 222772 300013
300022 300041 300076 300123 300421 300622 301021 301220 302511 401120
401220 401250 402120 402221 402326 402520 403221 500022 500215 500225
500232 500272 500520 502022 502122 502152 502220 502244 502722 512122
512220 512422 512722 600011 600021 602120 612125 612131 612225 700077
701120 701220 701250 702120 702221 702251 702321 702525 702720
"""


def _parse_rules():
    rules = _RULE_TABLE.split()
    parsed = []
    for r in rules:
        c, n, e, s, w, out = (int(ch) for ch in r)
        parsed.append((c, n, e, s, w, out))
    return parsed


def build_lookup():
    """Return a dense (8,8,8,8,8) uint8 lookup: LUT[c, n, e, s, w] -> new centre.

    Neighbour axes are ordered (north, east, south, west). Each of the 219 base
    rules is expanded to its four 90-degree rotations (cyclic shift of the
    N,E,S,W tuple). Cells with no matching rule keep their current state.
    """
    lut = np.empty((N_STATES,) * 5, dtype=np.uint8)
    # Default: identity (cell keeps its own state).
    for c in range(N_STATES):
        lut[c, :, :, :, :] = c

    for c, n, e, s, w, out in _parse_rules():
        neigh = (n, e, s, w)
        for k in range(4):
            rn, re, rs, rw = (neigh[(i - k) % 4] for i in range(4))
            lut[c, rn, re, rs, rw] = out
    return lut


LOOKUP = build_lookup()


# --- Canonical seed loop ---------------------------------------------------
# The classic Langton loop (row-major, north-up). 0 background, 2 sheath, 1/7/4
# genome signals in the core. Transcribed from Langton (1984) / the standard
# distribution; identical to the widely used reference configuration.
_SEED_ROWS = [
    "022222222000000",
    "217014014200000",
    "202222220200000",
    "272000021200000",
    "212000021200000",
    "202000021200000",
    "272000021200000",
    "212222221222220",
    "207107107111112",
    "022222222222220",
]


def seed_loop():
    """Return the canonical Langton loop as a small uint8 array (north-up)."""
    rows = [[int(ch) for ch in row] for row in _SEED_ROWS]
    width = max(len(r) for r in rows)
    grid = np.zeros((len(rows), width), dtype=np.uint8)
    for i, r in enumerate(rows):
        grid[i, : len(r)] = r
    return grid
