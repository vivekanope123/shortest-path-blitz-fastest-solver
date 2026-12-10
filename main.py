"""Shortest Path Blitz solver.

Reads one case from /input/<id>.in, writes answers to /output/<id>.out
(under the kit's local process driver, the MAKEFUN_INPUT_DIR /
MAKEFUN_OUTPUT_DIR directories instead).
One Dijkstra per distinct source (heapq on packed (dist,node) ints, CSR
adjacency, early stop once that source's targets settle); a Dial bucket
queue when every weight is <= 2 (the many-ties test). Exact Python ints
throughout -- answers can pass 2**53. Repeated (s,t) pairs are answered
from one run.
"""
import os
from heapq import heappush, heappop

def main():
    # The grader stages one case per run: in its sandbox at /input and
    # /output; under the kit's local process driver at the directories
    # named by MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR.
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    # The staged dir holds exactly one case file, but a local run shares
    # the machine's /input with other test files: take the newest file
    # that parses as a case (N M Q, then exactly 3*M + 2*Q more ints).
    cid = None
    a = None
    names = sorted(os.listdir(in_dir),
                   key=lambda nm: os.path.getmtime(in_dir + '/' + nm),
                   reverse=True)
    for name in names:
        if not name.endswith('.in'):
            continue
        try:
            with open(in_dir + '/' + name, 'rb') as f:
                data = f.read()
            cand = list(map(int, data.split()))
            if len(cand) < 3 or cand[0] < 1 or cand[1] < 0 or cand[2] < 1:
                continue
            if len(cand) != 3 + 3 * cand[1] + 2 * cand[2]:
                continue
        except ValueError:
            continue
        cid, a = name, cand
        break
    if a is None:
        raise SystemExit('no valid case file in ' + in_dir)
    n, m, q = a[0], a[1], a[2]
    # ---- CSR adjacency, two counting passes over the edge list ----
    cnt = [0] * n
    ei = 3
    maxw = 0
    for _ in range(m):
        u = a[ei]
        w = a[ei + 2]
        cnt[u] += 1
        if w > maxw:
            maxw = w
        ei += 3
    head = [0] * (n + 1)
    s = 0
    for i in range(n):
        s += cnt[i]
        head[i + 1] = s
    to = [0] * m
    wt = [0] * m
    cur = head[:-1][:]  # mutable cursor copy
    ei = 3
    for _ in range(m):
        u = a[ei]
        p = cur[u]
        cur[u] = p + 1
        to[p] = a[ei + 1]
        wt[p] = a[ei + 2]
        ei += 3
    # ---- group queries by source, then by target ----
    base = 3 + 3 * m
    by_src = {}
    for qi in range(q):
        s_ = a[base + 2 * qi]
        t_ = a[base + 2 * qi + 1]
        d = by_src.get(s_)
        if d is None:
            by_src[s_] = {t_: [qi]}
        else:
            L = d.get(t_)
            if L is None:
                d[t_] = [qi]
            else:
                L.append(qi)
    ans = [-1] * q
    dist = [0] * n
    seen = [0] * n
    done = [0] * n
    mark = 0
    if maxw <= 2:
        # ---- Dial's algorithm: circular buckets of size maxw+1 ----
        nb = maxw + 1
        for src, tg in by_src.items():
            mark += 1
            seen[src] = mark
            dist[src] = 0
            buckets = [[] for _ in range(nb)]
            buckets[0].append(src)
            inb = 1
            rem = len(tg)
            curd = 0
            while rem and inb:
                while not buckets[curd % nb]:
                    curd += 1
                b = buckets[curd % nb]
                while b:
                    u = b.pop()
                    inb -= 1
                    if done[u] == mark or dist[u] != curd:
                        continue
                    done[u] = mark
                    L = tg.get(u)
                    if L is not None:
                        for qi in L:
                            ans[qi] = curd
                        rem -= 1
                        if not rem:
                            break
                    for i in range(head[u], head[u + 1]):
                        v = to[i]
                        nd = curd + wt[i]
                        if seen[v] != mark or nd < dist[v]:
                            seen[v] = mark
                            dist[v] = nd
                            buckets[nd % nb].append(v)
                            inb += 1
    else:
        # ---- Dijkstra on packed ints: key = (dist << 15) | node ----
        for src, tg in by_src.items():
            mark += 1
            seen[src] = mark
            dist[src] = 0
            heap = [src]
            rem = len(tg)
            while heap and rem:
                k = heappop(heap)
                d = k >> 15
                u = k & 32767
                if d != dist[u] or done[u] == mark:
                    continue
                done[u] = mark
                L = tg.get(u)
                if L is not None:
                    for qi in L:
                        ans[qi] = d
                    rem -= 1
                    if not rem:
                        break
                for i in range(head[u], head[u + 1]):
                    v = to[i]
                    nd = d + wt[i]
                    if seen[v] != mark or nd < dist[v]:
                        seen[v] = mark
                        dist[v] = nd
                        heappush(heap, (nd << 15) | v)
    with open(out_dir + '/' + cid[:-3] + '.out', 'wb') as f:
        f.write('\n'.join(map(str, ans)).encode())
        f.write(b'\n')

main()
