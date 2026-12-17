"""Fastest maze shortest-path solver.

One test file holds several mazes separated by a blank line; one answer
line per maze: the fewest 4-directional moves from S to E, or -1.

The solver picks its search per maze, because no single search wins on
every shape:

* no walls at all: the answer is the Manhattan distance;
* few walls and S far from E (open grids, pillar lattices, sparse random
  walls): a breadth-first search over the whole grid held in one Python
  integer, one bit per cell, so each level is a handful of big-integer
  shifts and masks done in C.  It carries a level budget derived from
  the grid size and wall share; past the budget (a long winding path
  the wall share did not predict) it abandons the bitset and falls back
  to the cell search, so the worst case stays bounded;
* many walls (perfect mazes, serpentines): a plain level-by-level BFS
  over a mutable bytearray, marking visited cells as walls, with the
  row stride including the newline byte so left/right moves can never
  wrap and a padded wall row at each end removes bounds checks;
* everything else: the same bytearray search from both ends at once,
  always expanding the smaller frontier, which halves the explored
  area on open ground and finishes at once when one end is shut in.

Reads /input/<id>.in and writes /output/<id>.out; with no input
directory mounted it reads standard input and writes standard output,
for local testing.
"""

import os
import sys

# Translation tables, built once.
_t = bytearray(256)
_t[46] = 1  # '.'
_t[83] = 1  # 'S'
_t[69] = 2  # 'E'
_TBL_SINGLE = bytes(_t)  # wall/newline -> 0, open -> 1, E -> 2

_t = bytearray([3]) * 256
_t[46] = 0  # '.'
_t[83] = 1  # 'S' side
_t[69] = 2  # 'E' side
_TBL_BIDIR = bytes(_t)  # open -> 0, S side -> 1, E side -> 2, wall -> 3

_TBL_BIT = bytes.maketrans(b"#.\nSE", b"01011")


def _single(m, w, s, e):
    g = bytearray(w) + bytearray(m.translate(_TBL_SINGLE)) + bytearray(w)
    s += w
    e += w
    g[s] = 0
    front = [s]
    d = 0
    while front:
        d += 1
        nxt = []
        ap = nxt.append
        for p in front:
            n = p - 1
            if g[n]:
                if n == e:
                    return d
                g[n] = 0
                ap(n)
            n = p + 1
            if g[n]:
                if n == e:
                    return d
                g[n] = 0
                ap(n)
            n = p - w
            if g[n]:
                if n == e:
                    return d
                g[n] = 0
                ap(n)
            n = p + w
            if g[n]:
                if n == e:
                    return d
                g[n] = 0
                ap(n)
        front = nxt
    return -1


def _bidir(m, w, s, e):
    g = bytearray(b"\x03" * w) + bytearray(m.translate(_TBL_BIDIR)) \
        + bytearray(b"\x03" * w)
    s += w
    e += w
    fa = [s]
    fb = [e]
    da = 0
    db = 0
    while fa and fb:
        if len(fa) <= len(fb):
            da += 1
            nxt = []
            ap = nxt.append
            for p in fa:
                n = p - 1
                v = g[n]
                if v == 0:
                    g[n] = 1
                    ap(n)
                elif v == 2:
                    return da + db
                n = p + 1
                v = g[n]
                if v == 0:
                    g[n] = 1
                    ap(n)
                elif v == 2:
                    return da + db
                n = p - w
                v = g[n]
                if v == 0:
                    g[n] = 1
                    ap(n)
                elif v == 2:
                    return da + db
                n = p + w
                v = g[n]
                if v == 0:
                    g[n] = 1
                    ap(n)
                elif v == 2:
                    return da + db
            fa = nxt
        else:
            db += 1
            nxt = []
            ap = nxt.append
            for p in fb:
                n = p - 1
                v = g[n]
                if v == 0:
                    g[n] = 2
                    ap(n)
                elif v == 1:
                    return da + db
                n = p + 1
                v = g[n]
                if v == 0:
                    g[n] = 2
                    ap(n)
                elif v == 1:
                    return da + db
                n = p - w
                v = g[n]
                if v == 0:
                    g[n] = 2
                    ap(n)
                elif v == 1:
                    return da + db
                n = p + w
                v = g[n]
                if v == 0:
                    g[n] = 2
                    ap(n)
                elif v == 1:
                    return da + db
            fb = nxt
    return -1


def _bitset(m, w, s, e, budget):
    """Level BFS with the grid in one int; None if the budget runs out."""
    n = len(m)
    free = int(m.translate(_TBL_BIT), 2)
    f = 1 << (n - 1 - s)
    target = 1 << (n - 1 - e)
    free ^= f
    d = 0
    while f:
        d += 1
        if d > budget:
            return None
        f = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & free
        if f & target:
            return d
        free ^= f
    return -1


def solve(m):
    nl = m.find(b"\n")
    c = nl if nl >= 0 else len(m)
    w = c + 1
    s = m.find(b"S")
    e = m.find(b"E")
    sr, sc = divmod(s, w)
    er, ec = divmod(e, w)
    manhattan = abs(sr - er) + abs(sc - ec)
    if manhattan == 1:
        return 1
    walls = m.count(35)
    if walls == 0:
        return manhattan
    cells = len(m) - (len(m) // w)
    wall_share = walls / cells
    if wall_share <= 0.30 and cells >= 4000 and manhattan >= 60:
        budget = int(1500 * (1.0 - wall_share)) + 50
        if manhattan <= budget:
            ans = _bitset(m, w, s, e, budget)
            if ans is not None:
                return ans
            return _bidir(m, w, s, e)
    if wall_share > 0.58:
        return _single(m, w, s, e)
    return _bidir(m, w, s, e)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    data = None
    out_path = None
    try:
        names = [x for x in os.listdir(in_dir) if x.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        out_path = os.path.join(out_dir, name[:-3] + ".out")
    if data is None:
        data = sys.stdin.buffer.read()
    text = data.strip(b"\n")
    if text:
        answers = [str(solve(m)) for m in text.split(b"\n\n")]
        out = ("\n".join(answers) + "\n").encode()
    else:
        out = b""
    if out_path is not None:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_path, "wb") as fh:
            fh.write(out)
    else:
        sys.stdout.buffer.write(out)


if __name__ == "__main__":
    main()
