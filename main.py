"""Shortest Path Blitz solver v2.

One Dijkstra per distinct source on packed-int heap keys, CSR-free packed
adjacency sorted by weight, leaf-skip, lazy chain-through contraction,
Dial buckets for bounded small weights, dict mode for many sources.
Exact Python ints throughout. File I/O via MAKEFUN_INPUT_DIR /
MAKEFUN_OUTPUT_DIR with /input and /output fallbacks.
"""
import os
from heapq import heappush, heappop

INF = 1 << 62
MASK = 32767
_TRANS = bytes.maketrans(b' \n', b',,')


class _Ctx:
    object_hook = None
    parse_float = float
    parse_int = int
    strict = True
    object_pairs_hook = None
    memo = {}
    parse_constant = {'Infinity': float('inf'), '-Infinity': float('-inf'),
                      'NaN': float('nan')}.__getitem__

    def parse_object(self, *a):
        raise ValueError

    def parse_array(self, *a):
        raise ValueError

    def parse_string(self, *a):
        raise ValueError


def parse(data):
    if len(data) > 8192:
        try:
            from _json import make_scanner
            scan = make_scanner(_Ctx())
            txt = data.translate(_TRANS).decode()
            return scan('[' + txt + '0]', 0)[0]
        except Exception:
            pass
    return list(map(int, data.split()))


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    names = [nm for nm in os.listdir(in_dir) if nm.endswith('.in')]
    if len(names) == 1:
        cid = names[0]
        with open(in_dir + '/' + cid, 'rb') as f:
            a = parse(f.read())
    else:
        cid = None
        a = None
        for name in sorted(names,
                           key=lambda nm: os.path.getmtime(in_dir + '/' + nm),
                           reverse=True):
            try:
                with open(in_dir + '/' + name, 'rb') as f:
                    cand = parse(f.read())
            except Exception:
                continue
            if len(cand) < 3 or cand[0] < 1 or cand[1] < 0 or cand[2] < 1:
                continue
            if len(cand) not in (3 + 3 * cand[1] + 2 * cand[2],
                                 4 + 3 * cand[1] + 2 * cand[2]):
                continue
            cid, a = name, cand
            break
        if a is None:
            raise SystemExit('no valid case file in ' + in_dir)
    n, m, q = a[0], a[1], a[2]
    base = 3 + 3 * m
    ss = a[base:base + 2 * q:2]
    ts = a[base + 1:base + 2 * q:2]
    if m == 0:
        ans = [0 if s == t else -1 for s, t in zip(ss, ts)]
        write_out(out_dir, cid, ans)
        return
    # ---- packed adjacency: edge = (w << 15) | v ----
    adj = [[] for _ in range(n)]
    maxw = max(a[5:base:3], default=0)
    for i in range(3, base, 3):
        adj[a[i]].append((a[i + 2] << 15) | a[i + 1])
    # ---- group targets by source ----
    by_src = {}
    for s, t in zip(ss, ts):
        d = by_src.get(s)
        if d is None:
            by_src[s] = {t}
        else:
            d.add(t)
    dists = {}
    dict_mode = False
    if maxw <= 64 and len(by_src) * n <= 8 * (m + n):
        dial_all(adj, by_src, n, maxw, dists)
    elif len(by_src) * n > 4 * (m + n):
        dict_all(adj, by_src, dists)
        dict_mode = True
    else:
        heap_all(adj, by_src, n, ss, ts, dists)
    ans = []
    ap = ans.append
    if dict_mode:
        for s, t in zip(ss, ts):
            ap(dists[s].get(t, -1))
    else:
        for s, t in zip(ss, ts):
            d = dists[s][t]
            ap(d if d < INF else -1)
    write_out(out_dir, cid, ans)


def write_out(out_dir, cid, ans):
    data = ('\n'.join(map(str, ans)) + '\n').encode()
    fd = os.open(out_dir + '/' + cid[:-3] + '.out',
                 os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    os.write(fd, data)
    os.close(fd)
    os._exit(0)


def heap_all(adj, by_src, n, ss, ts, dists):
    # sort longer adjacency lists by weight, dedupe very long lists
    # (hub fan-out), and mark chain-through nodes in the same pass:
    # out-degree 1, not a query node, no self-loop.
    qnodes = set(ss)
    qnodes.update(ts)
    through = bytearray(n)
    nthr = 0
    for u in range(n):
        lst = adj[u]
        ln = len(lst)
        if ln > 64:
            best = {}
            for e in lst:
                v = e & MASK
                w = e >> 15
                if w < best.get(v, INF):
                    best[v] = w
            adj[u] = sorted((w << 15) | v for v, w in best.items())
        elif ln > 4:
            lst.sort()
        elif ln == 1 and u not in qnodes and (lst[0] & MASK) != u:
            through[u] = 1
            nthr += 1
    use_through = nthr > n // 16
    exit_node = [-1] * n
    exit_w = [0] * n
    resolved = bytearray(n)

    def resolve(v):
        # walk chain from through node v; memoize exit + added weight
        path = []
        seen = set()
        cur = v
        while through[cur] and not resolved[cur] and cur not in seen:
            seen.add(cur)
            path.append(cur)
            cur = adj[cur][0] & MASK
        if through[cur] and not resolved[cur]:
            ex, acc = -1, 0          # cycle with no exit
        elif through[cur]:
            ex, acc = exit_node[cur], exit_w[cur]
        else:
            ex, acc = cur, 0
        for node in reversed(path):
            if ex >= 0:
                acc += adj[node][0] >> 15
            exit_node[node] = ex
            exit_w[node] = acc
            resolved[node] = 1
        return exit_node[v], exit_w[v]

    for src, tg in by_src.items():
        dist = [INF] * n
        dist[src] = 0
        heap = [src]
        if len(tg) * 2 < n:
            is_t = bytearray(n)
            for x in tg:
                is_t[x] = 1
            rem = len(tg)
        else:
            is_t = None
            rem = 0
        while heap:
            k = heappop(heap)
            d = k >> 15
            u = k & MASK
            if d != dist[u]:
                continue
            if is_t is not None and is_t[u]:
                is_t[u] = 0
                rem -= 1
                if not rem:
                    break
            for e in adj[u]:
                nd = d + (e >> 15)
                v = e & MASK
                if use_through and through[v]:
                    if resolved[v]:
                        ex = exit_node[v]
                        if ex < 0:
                            continue
                        nd += exit_w[v]
                        v = ex
                    else:
                        ex, add = resolve(v)
                        if ex < 0:
                            continue
                        nd += add
                        v = ex
                if nd < dist[v]:
                    dist[v] = nd
                    if adj[v]:
                        heappush(heap, (nd << 15) | v)
        dists[src] = dist


def dial_all(adj, by_src, n, maxw, dists):
    nb = maxw + 1
    for src, tg in by_src.items():
        dist = [INF] * n
        dist[src] = 0
        buckets = [[] for _ in range(nb)]
        buckets[0].append(src)
        keys = []
        is_t = bytearray(n)
        for x in tg:
            is_t[x] = 1
        rem = len(tg)
        curd = 0
        inb = 1
        while rem and inb:
            b = buckets[curd % nb]
            if not b:
                nxt = curd + 1
                while keys:
                    k0 = heappop(keys)
                    if k0 > curd:
                        nxt = k0
                        break
                curd = nxt
                continue
            while b and rem:
                u = b.pop()
                inb -= 1
                if dist[u] != curd:
                    continue
                if is_t[u]:
                    is_t[u] = 0
                    rem -= 1
                    if not rem:
                        break
                for e in adj[u]:
                    nd = curd + (e >> 15)
                    v = e & MASK
                    if nd < dist[v]:
                        dist[v] = nd
                        if adj[v]:      # leaf-skip: answer read from dist
                            bb = buckets[nd % nb]
                            if not bb and nd > curd:
                                heappush(keys, nd)
                            bb.append(v)
                            inb += 1
        dists[src] = dist


def dict_all(adj, by_src, dists):
    for src, tg in by_src.items():
        dist = {src: 0}
        heap = [src]
        rem = set(tg)
        while heap and rem:
            k = heappop(heap)
            d = k >> 15
            u = k & MASK
            if d != dist.get(u):
                continue
            if u in rem:
                rem.discard(u)
                if not rem:
                    break
            for e in adj[u]:
                nd = d + (e >> 15)
                v = e & MASK
                if nd < dist.get(v, INF):
                    dist[v] = nd
                    if adj[v] or v in tg:
                        heappush(heap, (nd << 15) | v)
        dists[src] = dist


main()
