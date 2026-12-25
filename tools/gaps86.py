# Where may the tracer have lost a wire?  usage: gaps86.py block.cells wires.csv
# For every net on the block's pins: ends of its pieces that stop on (or within 14 px of) a piece of another net, with the via score there.
# The last table accepts every T joint with a clear via by itself: a guide for the eye, not a result (it makes false joins).
# T = the end meets a wire of the other direction, I = the two ends face each other on one track (a bend or a break).
import sys, json, collections, contextlib, io, numpy as np, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()): import extract86 as X
SEG = json.load(open(sys.argv[2][:-4] + '.json')); z = np.load(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/tiles86/vias_all.npz')['v']; z = z[z[:, 2] > .05]
g = collections.defaultdict(list)
for n, s in SEG.items(): g[X.fd(n)] += [(d, c, a, b) for c, a, b, d in s if b - a > 25]
def via(x, y): w = z[(abs(z[:, 0] - x) < 13) & (abs(z[:, 1] - y) < 13)]; return round(float(w[:, 2].max()), 2) if len(w) else 0
def nm(f): return X.name.get(f, f)
mine = {X.fd(p[0]) for k, c, r, P in X.P for p in P if p[0]}
ALL = [(f, *s) for f, v in g.items() for s in v]
def cand(f):
    out = {}
    for d, c, a, b in g[f]:
        for e in (a, b):
            for h, d2, c2, a2, b2 in ALL:
                if h == f: continue
                if d2 != d and abs(c2 - e) <= 14 and a2 - 14 <= c <= b2 + 14: k, x, y = 'T', *((c2, c) if d == 'H' else (c, c2))
                elif d2 == d and abs(c2 - c) <= 12 and (0 <= a2 - b <= 60 and e == b or 0 <= a - b2 <= 60 and e == a): k, x, y = 'I', *((e, c) if d == 'H' else (c, e))
                else: continue
                v = via(x, y); q = (k, round(x), round(y), v)
                if h not in out or v > out[h][3]: out[h] = q
        for h, d2, c2, a2, b2 in ALL:                                   # another net's end on this wire
            if h != f and d2 != d and a - 14 <= c2 <= b + 14:
                for e in (a2, b2):
                    if abs(e - c) <= 14:
                        x, y = (c2, c) if d == 'H' else (c, c2); v = via(x, y)
                        if h not in out or v > out[h][3]: out[h] = ('t', round(x), round(y), v)
    return out
if __name__ == '__main__':
    for f in sorted(mine, key=nm):
        c = sorted(cand(f).items(), key=lambda q: -q[1][3]); print(nm(f), '|', ' '.join(f'{nm(h)}{"*" if h in mine else ""}[{k} {x},{y} {v}]' for h, (k, x, y, v) in c if v >= .1 or h in mine)[:420])
    # second pass: accept every T / t with a clear via (0.4 and up), between any two nets of the block, and list what the pins are on then
    acc = []
    for f in list(g):
        for h, (k, x, y, v) in cand(f).items():
            if k in 'Tt' and v >= .4 and X.fd(f) != X.fd(h): acc.append((x, y, v, nm(f), nm(h))); X.par[X.fd(f)] = X.fd(h)
    G = collections.defaultdict(set); [G[X.fd(f)].add(s) for f in list(g) for s in g[f]]
    L = {f: max(s, key=lambda s: s[3] - s[2]) for f, s in G.items()}; N2 = {f: f'{s[0]}{round(s[1])}' for f, s in L.items()}
    print('accepted', len(acc))
    for k, c, r, P in X.P: print(f'{k:6}{c:3} ' + ' '.join(f'{y}:{N2.get(X.fd(p[0])) if p[0] else "?"}' for y, p in zip(r, P)))
