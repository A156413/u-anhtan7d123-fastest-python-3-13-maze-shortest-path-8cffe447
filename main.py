import os

# Byte -> cell code: walls and row ends become 255, open cells 0.
_TABLE = bytes(255 if i == 35 or i == 10 else 0 for i in range(256))
_OFFSET = 1000000  # codes above this belong to the search from E


def solve(maze):
    """Shortest S->E path length in one maze (bytes, rows joined by LF), or -1."""
    nl = maze.find(b"\n")
    width = (len(maze) if nl < 0 else nl) + 1  # row stride, LF included
    start = maze.find(b"S")
    goal = maze.find(b"E")
    gap = start - goal
    if gap == width or gap == -width:
        return 1
    if (gap == 1 or gap == -1) and start // width == goal // width:
        return 1
    if b"#" not in maze:
        sr, sc = divmod(start, width)
        er, ec = divmod(goal, width)
        return abs(sr - er) + abs(sc - ec)

    # Manhattan distance is a hard lower bound on any path; once a meeting
    # candidate reaches it (or the da+db+1 frontier bound below), no later
    # candidate can beat it, so the search can stop mid-level instead of
    # scanning the rest of a possibly huge frontier.
    manhattan = abs(start // width - goal // width) + abs(
        start % width - goal % width
    )

    # Flat codes with a wall row above and below. A row's LF is a wall, so
    # stepping left/right off a row lands on a wall, never wraps; the wall
    # rows stop steps off the top and bottom. Codes: 0 open, 255 wall,
    # 1.. from S (depth + 1, skipping 255), _OFFSET + 1.. from E.
    core = list(maze.translate(_TABLE))
    if not maze.endswith(b"\n"):
        core.append(255)
    dist = [255] * width + core + [255] * width
    start += width
    goal += width
    dist[start] = 1
    dist[goal] = _OFFSET + 1

    front_a = [start]  # frontier from S, all at depth da
    front_b = [goal]   # frontier from E, all at depth db
    da = 0
    db = 0
    best = _OFFSET
    offset = _OFFSET
    w = width
    while front_a and front_b:
        # Any path not yet seen crosses between the two frontiers (or
        # beyond), so it has at least da + db + 1 moves.
        bound = da + db + 1
        if bound >= best:
            break
        len_a = len(front_a)
        len_b = len(front_b)
        if len_a < len_b or (len_a == len_b and da <= db):
            code = da + 2
            if code >= 255:
                code += 1
            nxt = []
            append = nxt.append
            nd = da + 1
            # Meeting candidate for an E-side code d is nd + (d - offset - 1);
            # fold everything except d into one constant per level.
            k = nd - offset - 1
            for u in front_a:
                n = u - 1
                d = dist[n]
                if d == 0:
                    dist[n] = code
                    append(n)
                elif d > offset:
                    cand = d + k
                    if cand < best:
                        best = cand
                        if best == bound or best == manhattan:
                            return best
                n = u + 1
                d = dist[n]
                if d == 0:
                    dist[n] = code
                    append(n)
                elif d > offset:
                    cand = d + k
                    if cand < best:
                        best = cand
                        if best == bound or best == manhattan:
                            return best
                n = u - w
                d = dist[n]
                if d == 0:
                    dist[n] = code
                    append(n)
                elif d > offset:
                    cand = d + k
                    if cand < best:
                        best = cand
                        if best == bound or best == manhattan:
                            return best
                n = u + w
                d = dist[n]
                if d == 0:
                    dist[n] = code
                    append(n)
                elif d > offset:
                    cand = d + k
                    if cand < best:
                        best = cand
                        if best == bound or best == manhattan:
                            return best
            front_a = nxt
            da = nd
        else:
            code = offset + db + 2
            nxt = []
            append = nxt.append
            nd = db + 1
            # Meeting candidate for an S-side code d is nd + d - 1, or
            # nd + d - 2 once d has skipped past the wall code 255; fold
            # nd into both constants once per level.
            k1 = nd - 1
            k2 = nd - 2
            for u in front_b:
                n = u - 1
                d = dist[n]
                if d == 0:
                    dist[n] = code
                    append(n)
                elif d < offset and d != 255:
                    cand = d + k1 if d < 255 else d + k2
                    if cand < best:
                        best = cand
                        if best == bound or best == manhattan:
                            return best
                n = u + 1
                d = dist[n]
                if d == 0:
                    dist[n] = code
                    append(n)
                elif d < offset and d != 255:
                    cand = d + k1 if d < 255 else d + k2
                    if cand < best:
                        best = cand
                        if best == bound or best == manhattan:
                            return best
                n = u - w
                d = dist[n]
                if d == 0:
                    dist[n] = code
                    append(n)
                elif d < offset and d != 255:
                    cand = d + k1 if d < 255 else d + k2
                    if cand < best:
                        best = cand
                        if best == bound or best == manhattan:
                            return best
                n = u + w
                d = dist[n]
                if d == 0:
                    dist[n] = code
                    append(n)
                elif d < offset and d != 255:
                    cand = d + k1 if d < 255 else d + k2
                    if cand < best:
                        best = cand
                        if best == bound or best == manhattan:
                            return best
            front_b = nxt
            db = nd
    return best if best < _OFFSET else -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = os.listdir(in_dir)
    if not names:
        return
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    answers = []
    if data.strip():
        for maze in data.strip(b"\n").split(b"\n\n"):
            answers.append(str(solve(maze)))
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    out_path = os.path.join(out_dir, out_name)
    with open(out_path, "wb") as f:
        if answers:
            f.write(("\n".join(answers) + "\n").encode())
    os.chmod(out_path, 0o644)


if __name__ == "__main__":
    main()
