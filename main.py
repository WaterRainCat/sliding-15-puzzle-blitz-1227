"""Sliding 15-Puzzle Blitz: fastest exact solver.

Reads /input/<id>.in (1 to 14 boards, 4 lines of 4 numbers each, no count)
and writes /output/<id>.out with the fewest moves for each board, one per
line, in order.

Method: A* search guided by additive pattern databases. The 15 tiles are
split into three disjoint groups of five; table.txt holds, for each group,
a pattern table giving the fewest moves of that group's tiles needed to
bring them home (the blank's position included, moves of other tiles
counted as free). The three values add up to an admissible lower bound.
The same tables are read a second time for the transposed division of the
tiles (the board reflected in its main diagonal), and the larger of the
two bounds is used. Each table byte stores half the excess of the pattern
value over the group's Manhattan distance, so with MD the board's total
Manhattan distance the bound is MD + 2 * max(excess_a, excess_b).

Table index for a group packs cell positions in nibbles:
    p4<<20 | p3<<16 | p2<<12 | p1<<8 | p0<<4 | blank
The three group indices of one division are packed into a single integer
(24 bits each) and updated incrementally on every move. table.txt holds
the three tables concatenated and nibble-packed (even index in the low
nibble), lzma-compressed and base64-encoded.
"""

import base64
import heapq
import lzma
import os
import sys

GROUPS = [(1, 2, 3, 6, 7), (4, 8, 12, 11, 15), (5, 9, 10, 13, 14)]
TRANS = tuple((p % 4) * 4 + p // 4 for p in range(16))
NEIGH = []
for _i in range(16):
    _r, _c = divmod(_i, 4)
    _ns = []
    if _r > 0:
        _ns.append(_i - 4)
    if _r < 3:
        _ns.append(_i + 4)
    if _c > 0:
        _ns.append(_i - 1)
    if _c < 3:
        _ns.append(_i + 1)
    NEIGH.append(tuple(_ns))
NEIGH = tuple(NEIGH)
# MD[tile][cell]: Manhattan distance from cell to the tile's goal cell.
MD = tuple(
    tuple(abs(cell // 4 - (t - 1) // 4) + abs(cell % 4 - (t - 1) % 4)
          for cell in range(16))
    for t in range(16)
)
GOAL = 0
for _i in range(15):
    GOAL |= (_i + 1) << (4 * _i)


def load_tables():
    """Return the three nibble-packed tables (even index in the low nibble)."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "table.txt")
    with open(path, "rb") as fh:
        text = fh.read()
    packed = lzma.decompress(base64.b64decode(text))
    size = 1 << 23
    view = memoryview(packed)
    return view[:size], view[size:2 * size], view[2 * size:]


def division_setup(groups, transposed):
    """Per-tile (group, packed shift) and the group list for one division.

    For the transposed division the groups are the transposes of GROUPS and
    positions are read through TRANS, so the same tables apply.
    """
    if transposed:
        groups = [tuple(TRANS[t - 1] + 1 for t in g) for g in groups]
    tile_info = [0] * 16
    for gi, tiles in enumerate(groups):
        for i, t in enumerate(tiles):
            # multiplier for the tile's nibble in the packed group indices:
            # 24 bits per group, nibble shift 4*(i+1) inside the group index
            tile_info[t] = 1 << (24 * gi + 4 * (i + 1))
    return groups, tile_info


def pack_indices(groups, pos_of, blank, transposed):
    packed = 0
    for gi, tiles in enumerate(groups):
        idx = TRANS[blank] if transposed else blank
        for i, t in enumerate(tiles):
            p = pos_of[t]
            if transposed:
                p = TRANS[p]
            idx |= p << (4 * (i + 1))
        packed |= idx << (24 * gi)
    return packed


def solve(board, tables, setup_a, setup_b):
    """Fewest moves to solve one board (list of 16 ints, 0 = blank)."""
    pos_of = [0] * 16
    code = 0
    md = 0
    for i, t in enumerate(board):
        pos_of[t] = i
        code |= t << (4 * i)
        if t:
            md += MD[t][i]
    if code == GOAL:
        return 0
    blank = pos_of[0]
    groups_a, info_a = setup_a
    groups_b, info_b = setup_b
    pa = pack_indices(groups_a, pos_of, blank, False)
    pb = pack_indices(groups_b, pos_of, blank, True)
    t0, t1, t2 = tables
    mask = (1 << 24) - 1
    step = 1 + (1 << 24) + (1 << 48)  # blank nibble of each group index

    def excess(p):
        i = p & mask
        j = (p >> 24) & mask
        k = p >> 48
        return (((t0[i >> 1] >> ((i & 1) << 2)) & 15)
                + ((t1[j >> 1] >> ((j & 1) << 2)) & 15)
                + ((t2[k >> 1] >> ((k & 1) << 2)) & 15))

    ea = excess(pa)
    eb = excess(pb)
    h = md + 2 * (ea if ea >= eb else eb)
    # heap item: (f, -g, code, blank, g, md, packed_a, packed_b)
    heap = [(h, 0, code, blank, 0, md, pa, pb)]
    best = {code: 0}
    push = heapq.heappush
    pop = heapq.heappop
    while heap:
        f, negg, code, blank, g, md, pa, pb = pop(heap)
        if best.get(code, -1) != g:
            continue
        if code == GOAL:
            return g
        ng = g + 1
        tblank = TRANS[blank]
        for nb in NEIGH[blank]:
            tile = (code >> (4 * nb)) & 15
            ncode = code + (tile << (4 * blank)) - (tile << (4 * nb))
            if best.get(ncode, 999) <= ng:
                continue
            db = nb - blank
            npa = pa + db * step - db * info_a[tile]
            dtb = TRANS[nb] - tblank
            npb = pb + dtb * step - dtb * info_b[tile]
            nmd = md + MD[tile][blank] - MD[tile][nb]
            ea = excess(npa)
            eb = excess(npb)
            nh = nmd + 2 * (ea if ea >= eb else eb)
            best[ncode] = ng
            push(heap, (ng + nh, -ng, ncode, nb, ng, nmd, npa, npb))
    return -1  # unreachable for solvable boards


def main():
    tables = load_tables()
    setup_a = division_setup(GROUPS, False)
    setup_b = division_setup(GROUPS, True)
    if os.path.isdir("/input"):
        names = [n for n in os.listdir("/input") if n.endswith(".in")]
        names.sort()
        name = names[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read()
        out_path = os.path.join("/output", name[:-3] + ".out")
    else:
        # Local use: boards on stdin, answers on stdout.
        data = sys.stdin.buffer.read()
        out_path = None
    nums = list(map(int, data.split()))
    answers = []
    for b in range(len(nums) // 16):
        answers.append(str(solve(nums[b * 16:(b + 1) * 16],
                                 tables, setup_a, setup_b)))
    text = "\n".join(answers) + "\n"
    if out_path is None:
        sys.stdout.write(text)
    else:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "w") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
