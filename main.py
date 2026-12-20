import os

# Byte translation for grid rows: '#' (35) -> 1 (wall), everything else -> 0.
_TAB = bytes(1 if i == 35 else 0 for i in range(256))


def _monotone(g, W, s, e, sr, sc, er, ec, man):
    """Try to reach E using only moves that shrink the Manhattan distance.

    Any such path has length == man, so reaching E proves the answer.
    Returns man on success, None on failure (grid marks are then undone).
    The search is capped so a failure costs little next to the full BFS.
    """
    dr = W if er > sr else -W
    dc = 1 if ec > sc else -1
    erp = er + 1
    ecp = ec + 1
    g[s] = 4
    stack = [s]
    seen = [s]
    push = stack.append
    mark = seen.append
    cap = 2048 + 6 * man
    pops = 0
    while stack:
        u = stack.pop()
        pops += 1
        if pops > cap:
            break
        r, c = divmod(u, W)
        rv = erp - r
        rh = ecp - c
        if rv and rh:
            # Push the less preferred move first so the preferred pops first.
            if abs(rv) >= abs(rh):
                first = u + dr
                second = u + dc
            else:
                first = u + dc
                second = u + dr
            if second == e or first == e:
                return man
            if g[second] == 0:
                g[second] = 4
                push(second)
                mark(second)
            if g[first] == 0:
                g[first] = 4
                push(first)
                mark(first)
        elif rv:
            v = u + dr
            if v == e:
                return man
            if g[v] == 0:
                g[v] = 4
                push(v)
                mark(v)
        elif rh:
            v = u + dc
            if v == e:
                return man
            if g[v] == 0:
                g[v] = 4
                push(v)
                mark(v)
    for v in seen:
        g[v] = 0
    return None


def _bidir(g, W, s, e):
    """Bidirectional level-by-level BFS over the padded byte grid.

    g values: 0 open/unvisited, 1 wall, 2 reached from S, 3 reached from E.
    The padded wall border means neighbours are always u-1, u+1, u-W, u+W
    with no bounds checks and no row wrap. Each step expands the smaller
    frontier by one whole level. When an expansion first touches a cell of
    the other side, that cell's other-side distance equals the other side's
    current depth (otherwise the touching cell would already belong to the
    other side), so the answer is ds + de at that moment.
    """
    g[s] = 2
    g[e] = 3
    fs = [s]
    fe = [e]
    ds = 0
    de = 0
    while fs and fe:
        # Expand the S side unless the E frontier is clearly smaller.
        # The 0.8 bias keeps no-path mazes with two large components from
        # paying for a full exploration of both sides, at a small cost on
        # path mazes where the two balls are balanced.
        if len(fs) * 10 <= len(fe) * 8:
            ds += 1
            nf = []
            ap = nf.append
            for u in fs:
                v = u - 1
                x = g[v]
                if x == 0:
                    g[v] = 2
                    ap(v)
                elif x == 3:
                    return ds + de
                v = u + 1
                x = g[v]
                if x == 0:
                    g[v] = 2
                    ap(v)
                elif x == 3:
                    return ds + de
                v = u - W
                x = g[v]
                if x == 0:
                    g[v] = 2
                    ap(v)
                elif x == 3:
                    return ds + de
                v = u + W
                x = g[v]
                if x == 0:
                    g[v] = 2
                    ap(v)
                elif x == 3:
                    return ds + de
            fs = nf
        else:
            de += 1
            nf = []
            ap = nf.append
            for u in fe:
                v = u - 1
                x = g[v]
                if x == 0:
                    g[v] = 3
                    ap(v)
                elif x == 2:
                    return ds + de
                v = u + 1
                x = g[v]
                if x == 0:
                    g[v] = 3
                    ap(v)
                elif x == 2:
                    return ds + de
                v = u - W
                x = g[v]
                if x == 0:
                    g[v] = 3
                    ap(v)
                elif x == 2:
                    return ds + de
                v = u + W
                x = g[v]
                if x == 0:
                    g[v] = 3
                    ap(v)
                elif x == 2:
                    return ds + de
            fe = nf
    return -1


def _solve(block):
    lines = block.split(b"\n")
    if lines and lines[-1] == b"":
        lines.pop()
    C = len(lines[0])
    R = len(lines)
    sr, sc = divmod(block.find(b"S"), C + 1)
    er, ec = divmod(block.find(b"E"), C + 1)
    if R == 1:
        lo, hi = (sc, ec) if sc < ec else (ec, sc)
        return hi - lo if lines[0].find(b"#", lo, hi) < 0 else -1
    if C == 1:
        lo, hi = (sr, er) if sr < er else (er, sr)
        return hi - lo if block.find(b"#", lo * 2, hi * 2) < 0 else -1
    man = abs(er - sr) + abs(ec - sc)
    if man == 1:
        return 1
    walls = block.count(b"#")
    if walls == 0:
        return man
    W = C + 2
    g = bytearray(b"\x01") * (W * (R + 2))
    tab = _TAB
    off = W + 1
    for row in lines:
        g[off:off + C] = row.translate(tab)
        off += W
    s = (sr + 1) * W + sc + 1
    e = (er + 1) * W + ec + 1
    if walls * 10 < 3 * R * C:  # wall density under 30%
        ans = _monotone(g, W, s, e, sr, sc, er, ec, man)
        if ans is not None:
            return ans
    return _bidir(g, W, s, e)


def main():
    idir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    odir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = [f for f in os.listdir(idir) if f.endswith(".in")][0]
    with open(os.path.join(idir, name), "rb") as f:
        data = f.read()
    ans = []
    for block in data.split(b"\n\n"):
        if block.strip(b"\n"):
            ans.append(_solve(block))
    out = ("\n".join(map(str, ans)) + "\n").encode() if ans else b""
    with open(os.path.join(odir, os.path.splitext(name)[0] + ".out"), "wb") as f:
        f.write(out)


main()
