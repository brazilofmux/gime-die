# Nets on every latch pin (cells86/latches.json from latches86.py), joined across stitches; then clock groups.
# A pin's wire is the horizontal track on its row inside the cell (|dx| <= 185). Output: cells86/latchnets.json
import sys, os, json, collections, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import followx86 as F
G = F.G; L = json.load(open(f'{G}/cells86/latches.json')); 
def dy(o): return -5 if o['flip'] else 5      # template row -> track row; the sign follows the cell's orientation
par = {}
def find(a):
    par.setdefault(a, a)
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
def join(a, b): par[find(a)] = find(b)
def key(n, r): return f'{n}:{r}'
# join the same wire seen in two stitches: sample every segment of every net that matters (lazy closure)
_done = set()
def close(n, r):
    todo = [(n, r)]
    while todo:
        n, r = todo.pop()
        if (n, r) in _done: continue
        _done.add((n, r)); find(key(n, r))
        for kind, px, py in F.centreline(n, r):
            for m in F.S:
                if m == n: continue
                e = F.S[m]['ext']; u, v = F.conv(n, m, px, py)
                if e[0] + 12 <= u <= e[2] - 12 and e[1] + 12 <= v <= e[3] - 12:
                    q = F.at(m, u, v, layer=kind)
                    if q is not None: join(key(n, r), key(m, q)); todo.append((m, q))
def rownets(cx, y, half=185):
    """nets on horizontal tracks at row y inside the cell, with the span each covers"""
    c = collections.Counter()
    for n, s in F.S.items():
        e = s['ext']
        if not (e[0] + 10 < cx - half and cx + half < e[2] - 10 and e[1] + 10 < y < e[3] - 10): continue
        yy = int((y - s['oy']) * s['PH']); xs = ((np.arange(cx - half, cx + half, 4) - s['ox']) * s['PH']).astype(int); w = s['Hl'][yy - 7:yy + 8][:, xs]
        for h in np.unique(w):
            if h: c[(n, int(s['root'][h]))] += int((w == h).any(0).sum())
    return [k for k, v in c.items() if v >= 6]
if __name__ == '__main__':
    P = {}
    for o in L:
        for p, y in o['rows'].items():
            q = rownets(o['cx'], y + (-5 if p in ('Q', 'Q2') else dy(o)))
            for n, r in q: close(n, r)
            for a in q[1:]: join(key(*q[0]), key(*a))             # one row = one wire (gaps are rails and pads)
            P[o['id'], p] = q
    pin = {k: (find(key(*q[0])) if q else None) for k, q in P.items()}; big = collections.Counter(v for v in pin.values() if v)
    print('pins with a wire:', {p: sum(1 for (i, q), v in pin.items() if q == p and v) for p in ('D', 'C', 'CB', 'CLR', 'Q', 'Q2')}, 'of', len(L))
    grp = lambda p: {n: sorted(i for (i, q), v in pin.items() if q == p and v == n) for n in {v for (i, q), v in pin.items() if q == p and v}}
    C, B = grp('C'), grp('CB'); pc = {(a, b) for g in C.values() for a in g for b in g if a < b}; pb = {(a, b) for g in B.values() for a in g for b in g if a < b}
    print('latch pairs sharing C: %d, sharing CB: %d, both: %d' % (len(pc), len(pb), len(pc & pb)), '| chance overlap %.1f' % (len(pc) * len(pb) / (len(L) * (len(L) - 1) / 2)))
    sw = {(a, b) for (a, p), v in pin.items() if p == 'C' and v for (b, q), w in pin.items() if q == 'CB' and w == v}; print('latch pairs where one C is the other CB (opposite phase, or a short):', len([s for s in sw if s[0] < s[1]]), 'same latch:', len([s for s in sw if s[0] == s[1]]))
    for nm, g in (('C', C), ('CB', B), ('CLR', grp('CLR')), ('D', grp('D'))): print(nm, 'groups >=2:', sorted((v for v in g.values() if len(v) > 1), key=len, reverse=True)[:14])
    mx = collections.Counter(); [mx.update([(p, q)]) for (i, p), v in pin.items() if v and p in ('Q', 'Q2') for (j, q), w in pin.items() if w == v and q in ('D', 'C', 'CB', 'CLR') and i != j]; print('output -> pin links', dict(mx))
    json.dump(dict(pins={f'{i}:{p}': v for (i, p), v in pin.items()}), open(f'{G}/cells86/latchnets.json', 'w'), indent=0)
