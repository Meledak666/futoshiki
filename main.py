import os
import sys

POP = [i.bit_count() for i in range(256)]
MINB = [0] * 256
MAXB = [0] * 256
for _m in range(1, 256):
    MINB[_m] = (_m & -_m).bit_length()
    MAXB[_m] = _m.bit_length()
LT = [0] + [(1 << (v - 1)) - 1 for v in range(1, 10)]
GT = [0xFF ^ ((1 << v) - 1) for v in range(10)]
GEO = {}


def geo(n):
    g = GEO.get(n)
    if g is None:
        peers = []
        for r in range(n):
            for c in range(n):
                peers.append(tuple([r * n + cc for cc in range(n) if cc != c]
                                   + [rr * n + c for rr in range(n) if rr != r]))
        units = []
        for r in range(n):
            units.append(tuple(r * n + c for c in range(n)))
        for c in range(n):
            units.append(tuple(r * n + c for r in range(n)))
        ubit = tuple((1 << (i // n)) | (1 << (n + i % n)) for i in range(n * n))
        g = (peers, units, ubit)
        GEO[n] = g
    return g


def solve_one(n, giv, ineqs):
    peers, units, ubit = geo(n)
    nn = n * n
    less = [None] * nn
    greater = [None] * nn
    deg = [0] * nn
    for a, b in ineqs:
        la = less[a]
        if la is None:
            less[a] = [b]
        else:
            la.append(b)
        gb = greater[b]
        if gb is None:
            greater[b] = [a]
        else:
            gb.append(a)
        deg[a] += 1
        deg[b] += 1
    full = (1 << n) - 1
    d0 = [full] * nn
    stack0 = []
    for i, v in enumerate(giv):
        if v:
            d0[i] = 1 << (v - 1)
            stack0.append(i)
    for a, b in ineqs:
        stack0.append(a)
        stack0.append(b)

    def propagate(d, stack, dirty_mask, _peers=peers, _less=less,
                  _greater=greater, _units=units, _ubit=ubit, _full=full,
                  _MINB=MINB, _MAXB=MAXB, _LT=LT, _GT=GT):
        while True:
            push = stack.append
            pop = stack.pop
            while stack:
                i = pop()
                m = d[i]
                if m == 0:
                    return False
                if m & (m - 1) == 0:
                    nm = ~m
                    for j in _peers[i]:
                        dm = d[j]
                        if dm & m:
                            dm &= nm
                            d[j] = dm
                            if dm == 0:
                                return False
                            dirty_mask |= _ubit[j]
                            push(j)
                li = _less[i]
                if li:
                    gt = _GT[_MINB[m]]
                    for j in li:
                        dm = d[j]
                        nd = dm & gt
                        if nd != dm:
                            if nd == 0:
                                return False
                            d[j] = nd
                            dirty_mask |= _ubit[j]
                            push(j)
                gi = _greater[i]
                if gi:
                    lt = _LT[_MAXB[m]]
                    for j in gi:
                        dm = d[j]
                        nd = dm & lt
                        if nd != dm:
                            if nd == 0:
                                return False
                            d[j] = nd
                            dirty_mask |= _ubit[j]
                            push(j)
            scan = dirty_mask
            dirty_mask = 0
            if scan == 0:
                return True
            changed = []
            cpush = changed.append
            while scan:
                u = (scan & -scan).bit_length() - 1
                scan &= scan - 1
                unit = _units[u]
                once = 0
                twice = 0
                assigned = 0
                for i in unit:
                    m = d[i]
                    twice |= once & m
                    once |= m
                    if m & (m - 1) == 0:
                        assigned |= m
                if once != _full:
                    return False
                singles = once & ~twice & ~assigned
                while singles:
                    b = singles & -singles
                    singles ^= b
                    for i in unit:
                        if d[i] & b:
                            if d[i] != b:
                                d[i] = b
                                cpush(i)
                                dirty_mask |= _ubit[i]
                            break
            if not changed:
                if dirty_mask:
                    continue
                return True
            stack = changed

    def search(d, _POP=POP, _deg=deg, _ubit=ubit):
        bi = -1
        bs = 999
        bm = 0
        for i, m in enumerate(d):
            p = _POP[m]
            if p > 1:
                sc = (p << 3) - _deg[i]
                if sc < bs:
                    bs = sc
                    bi = i
                    bm = m
        if bi < 0:
            return d
        vals = []
        m = bm
        while m:
            b = m & -m
            m ^= b
            vals.append(b)
        vals.reverse()
        for b in vals:
            nd = d[:]
            nd[bi] = b
            if propagate(nd, [bi], _ubit[bi]):
                r = search(nd)
                if r is not None:
                    return r
        return None

    propagate(d0, stack0, (1 << (2 * n)) - 1)
    r = search(d0)
    return [MAXB[m] for m in r]


def run(data):
    t = list(map(int, data.split()))
    if not t:
        return b""
    i = 1
    out = []
    for _ in range(t[0]):
        n = t[i]
        k = t[i + 1]
        i += 2
        giv = t[i:i + n * n]
        i += n * n
        ineqs = []
        for _ in range(k):
            ineqs.append((t[i] * n + t[i + 1], t[i + 2] * n + t[i + 3]))
            i += 4
        sol = solve_one(n, giv, ineqs)
        for r in range(n):
            out.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    return ("\n".join(out) + "\n").encode()


def main():
    try:
        names = [x for x in os.listdir("/input") if x.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        result = run(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "wb") as f:
            f.write(result)
    else:
        sys.stdout.buffer.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
