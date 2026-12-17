import os
import sys

sys.setrecursionlimit(10000)


def max_clique_size(n, adj):
    """Tomita MCQ max clique on bitmask adjacency (no self loops)."""
    best = [0]

    def color_sort(cands):
        # Greedy coloring: returns vertices ordered by color class, with bounds.
        verts = []
        bounds = []
        color = 0
        rest = cands
        while rest:
            color += 1
            avail = rest
            while avail:
                lsb = avail & -avail
                v = lsb.bit_length() - 1
                verts.append(v)
                bounds.append(color)
                rest &= ~lsb
                avail &= ~lsb
                avail &= ~adj[v]
        return verts, bounds

    def expand(cands, depth):
        verts, bounds = color_sort(cands)
        for i in range(len(verts) - 1, -1, -1):
            if depth + bounds[i] <= best[0]:
                return
            v = verts[i]
            new_cands = cands & adj[v]
            if new_cands:
                expand(new_cands, depth + 1)
            elif depth + 1 > best[0]:
                best[0] = depth + 1
            cands &= ~(1 << v)

    if n:
        expand((1 << n) - 1, 0)
    return best[0]


def cover_size(n, adj):
    """Exact minimum vertex cover size for n <= 40 (bitmask branch & bound)."""
    if n == 0:
        return 0
    # Split into connected components; covers add up.
    seen = 0
    total = 0
    for s in range(n):
        if (seen >> s) & 1:
            continue
        comp = 0
        stack = [s]
        seen |= 1 << s
        while stack:
            x = stack.pop()
            comp |= 1 << x
            nb = adj[x] & ~seen
            while nb:
                lsb = nb & -nb
                y = lsb.bit_length() - 1
                nb ^= lsb
                seen |= 1 << y
                stack.append(y)
        verts = []
        m = comp
        while m:
            lsb = m & -m
            verts.append(lsb.bit_length() - 1)
            m ^= lsb
        if len(verts) == 1:
            continue  # isolated vertex needs no cover
        index = {v: i for i, v in enumerate(verts)}
        sub = [0] * len(verts)
        for v in verts:
            mask = 0
            nb = adj[v] & comp
            while nb:
                lsb = nb & -nb
                mask |= 1 << index[lsb.bit_length() - 1]
                nb ^= lsb
            sub[index[v]] = mask
        total += cover_connected(len(verts), sub)
    return total


def cover_connected(n, adj):
    full = (1 << n) - 1
    # Dense graph: cover = n - alpha, alpha = max clique of complement.
    edges2 = sum(a.bit_count() for a in adj)
    if edges2 > n * (n - 1) // 3:
        comp_adj = [full & ~adj[i] & ~(1 << i) for i in range(n)]
        return n - max_clique_size(n, comp_adj)

    # Greedy max-degree cover gives the initial upper bound.
    alive = full
    ub = 0
    while True:
        best_v, best_d, m = -1, 0, alive
        while m:
            lsb = m & -m
            i = lsb.bit_length() - 1
            m ^= lsb
            d = (adj[i] & alive).bit_count()
            if d > best_d:
                best_d, best_v = d, i
        if best_d == 0:
            break
        ub += 1
        alive &= ~(1 << best_v)
    best = [ub]

    def matching_lb(alive):
        # Greedy maximal matching size is a valid lower bound.
        used = 0
        cnt = 0
        m = alive
        while m:
            lsb = m & -m
            i = lsb.bit_length() - 1
            m ^= lsb
            if (used >> i) & 1:
                continue
            nb = adj[i] & alive & ~used
            if nb:
                j = (nb & -nb).bit_length() - 1
                used |= (1 << i) | (1 << j)
                cnt += 1
        return cnt

    def dfs(alive, chosen):
        if chosen >= best[0]:
            return
        # Leaf reduction: a degree-1 vertex forces its neighbour in.
        while True:
            m = alive
            forced = -1
            while m:
                lsb = m & -m
                i = lsb.bit_length() - 1
                m ^= lsb
                nb = adj[i] & alive
                if nb and nb & (nb - 1) == 0:
                    forced = nb.bit_length() - 1
                    break
            if forced < 0:
                break
            chosen += 1
            if chosen >= best[0]:
                return
            alive &= ~(1 << forced)
        # Find first uncovered edge.
        m = alive
        edge = None
        while m:
            lsb = m & -m
            i = lsb.bit_length() - 1
            m ^= lsb
            nb = adj[i] & alive
            if nb:
                edge = (i, (nb & -nb).bit_length() - 1)
                break
        if edge is None:
            best[0] = chosen
            return
        if chosen + matching_lb(alive) >= best[0]:
            return
        # Branch on a max-degree vertex v: take v, or take all neighbours.
        v, dv, m = edge[0], -1, alive
        while m:
            lsb = m & -m
            i = lsb.bit_length() - 1
            m ^= lsb
            d = (adj[i] & alive).bit_count()
            if d > dv:
                v, dv = i, d
        dfs(alive & ~(1 << v), chosen + 1)
        nb = adj[v] & alive
        if chosen + dv < best[0]:
            dfs(alive & ~nb & ~(1 << v), chosen + dv)

    dfs(full, 0)
    return best[0]


def solve_bytes(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    it = iter(nums)
    t = next(it)
    out = []
    for _ in range(t):
        n = next(it)
        m = next(it)
        adj = [0] * n
        for _ in range(m):
            u = next(it)
            v = next(it)
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        out.append(str(cover_size(n, adj)))
    return "\n".join(out) + "\n"


def main():
    in_dir = "/input"
    if os.path.isdir(in_dir):
        files = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
        if files:
            os.makedirs("/output", exist_ok=True)
            for name in files:
                with open(os.path.join(in_dir, name), "rb") as fh:
                    result = solve_bytes(fh.read())
                out_name = name[:-3] + ".out"
                with open(os.path.join("/output", out_name), "w") as fh:
                    fh.write(result)
            return
    sys.stdout.write(solve_bytes(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
