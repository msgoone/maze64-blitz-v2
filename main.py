import os

# Walls and row separators become '0'; every open cell becomes '1'.
TAB = bytes(48 if i in (35, 10) else 49 for i in range(256))
WALL = 35


def flat_answer(blk, width, s, e):
    """Bidirectional BFS over flat indices; expand the smaller level.

    Used for corridor-like mazes, where a bitboard would need one
    big-integer layer per step of a very long answer.  Sentinel wall
    rows top and bottom (the row separators already guard the sides)
    keep the inner loop free of bounds checks; '#' and the separator
    are both <= WALL, every open cell is above it.
    """
    pad = b"#" * width
    grid = pad + blk + pad
    s += width
    e += width
    seen = bytearray(len(grid))
    seen[s] = 1
    seen[e] = 2
    qa = [s]
    qb = [e]
    ha = hb = 0
    da = db = 0
    while ha < len(qa) and hb < len(qb):
        # Level sizes: qa[ha:la] and qb[hb:lb] are the frontiers.
        la = len(qa)
        lb = len(qb)
        if la - ha <= lb - hb:
            da += 1
            add = qa.append
            for i in range(ha, la):
                p = qa[i]
                q = p - 1
                if not seen[q]:
                    if grid[q] > WALL:
                        seen[q] = 1
                        add(q)
                elif seen[q] == 2:
                    return da + db
                q = p + 1
                if not seen[q]:
                    if grid[q] > WALL:
                        seen[q] = 1
                        add(q)
                elif seen[q] == 2:
                    return da + db
                q = p - width
                if not seen[q]:
                    if grid[q] > WALL:
                        seen[q] = 1
                        add(q)
                elif seen[q] == 2:
                    return da + db
                q = p + width
                if not seen[q]:
                    if grid[q] > WALL:
                        seen[q] = 1
                        add(q)
                elif seen[q] == 2:
                    return da + db
            ha = la
        else:
            db += 1
            add = qb.append
            for i in range(hb, lb):
                p = qb[i]
                q = p - 1
                if not seen[q]:
                    if grid[q] > WALL:
                        seen[q] = 2
                        add(q)
                elif seen[q] == 1:
                    return da + db
                q = p + 1
                if not seen[q]:
                    if grid[q] > WALL:
                        seen[q] = 2
                        add(q)
                elif seen[q] == 1:
                    return da + db
                q = p - width
                if not seen[q]:
                    if grid[q] > WALL:
                        seen[q] = 2
                        add(q)
                elif seen[q] == 1:
                    return da + db
                q = p + width
                if not seen[q]:
                    if grid[q] > WALL:
                        seen[q] = 2
                        add(q)
                elif seen[q] == 1:
                    return da + db
            hb = lb
    return -1


def bit_answer(blk, width, s, e):
    """Bidirectional bitboard BFS; expand the smaller frontier.

    Frontier-intersection alone is exact: the first layer of either
    side to touch the other side's frontier lies on a shortest path
    (a shortest-path cell at the other frontier's depth is reached
    no later than any cell beyond it).  So no visited-set inversion
    or second meeting check is needed per layer, and an unreachable
    pocket exhausts itself while the open side barely expands.
    """
    size = len(blk)
    unseen_a = int(blk.translate(TAB), 2)
    unseen_b = unseen_a
    front_a = 1 << (size - 1 - s)
    front_b = 1 << (size - 1 - e)
    unseen_a ^= front_a
    unseen_b ^= front_b
    da = db = 0
    na = nb = 1
    # Total bitboard layers equal the answer whatever the order, so
    # choosing the smaller frontier only pays while a pocket might
    # still exhaust itself; once both frontiers are wide, expand one
    # side only and stop paying bit_count() per layer.
    while front_a and front_b and (na <= 48 or nb <= 48):
        if na <= nb:
            front_a = ((front_a << 1) | (front_a >> 1) |
                       (front_a << width) | (front_a >> width)) & unseen_a
            da += 1
            if front_a & front_b:
                return da + db
            unseen_a ^= front_a
            na = front_a.bit_count()
        else:
            front_b = ((front_b << 1) | (front_b >> 1) |
                       (front_b << width) | (front_b >> width)) & unseen_b
            db += 1
            if front_b & front_a:
                return da + db
            unseen_b ^= front_b
            nb = front_b.bit_count()
    if not front_a or not front_b:
        return -1
    while front_a:
        front_a = ((front_a << 1) | (front_a >> 1) |
                   (front_a << width) | (front_a >> width)) & unseen_a
        da += 1
        if front_a & front_b:
            return da + db
        unseen_a ^= front_a
    return -1


def solve(data):
    find = data.find
    pos = find(b"\n") + 1
    total = int(data[:pos - 1])
    out = []
    for _ in range(total):
        sp = find(b" ", pos)
        nl = find(b"\n", sp)
        rows = int(data[pos:sp])
        cols = int(data[sp + 1:nl])
        start = nl + 1
        end = start + rows * (cols + 1)
        blk = data[start:end]
        pos = end
        width = cols + 1
        s = blk.find(83)
        e = blk.find(69)
        # Corridor/perfect/serpentine mazes are wall-dense and have
        # long answers: flat BFS visits each open cell once instead
        # of paying a big-integer layer per step.  Open grids keep
        # the bitboard, whose layer count is the short answer.
        if blk.count(35) * 5 > len(blk) * 2:
            out.append(str(flat_answer(blk, width, s, e)))
        else:
            out.append(str(bit_answer(blk, width, s, e)))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        name = os.listdir("/input")[0]
    except (OSError, IndexError):
        import sys
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))
        return
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    result = solve(data)
    stem = name[:-3] if name.endswith(".in") else name
    fd = os.open("/output/" + stem + ".out",
                 os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    os.write(fd, result)
    os.close(fd)
    os._exit(0)


main()
