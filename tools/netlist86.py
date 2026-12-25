# Pins and nets of every logic cell in a block of the 1986, from the photos alone (nothing is looked up in the Verilog).
# usage: netlist86.py out.csv col:y0:y1 ...
# A wire on a row of a cell is a PIN if there is a via between the two metals on that row inside the cell, else it only passes over.
# via = best score of vias_all.npz on the row. It misses pins of flip-flops, whose vias lie outside the window; extract86.py takes the pin rows from the transistor photo instead.
# net = name of the wire: joined across the photo stitches, called V x or H y after its longest piece. Two nets of one name are numbered.
import sys, os, csv, json, collections, contextlib, io, runpy, numpy as np; from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CC = [24802, 23907, 23013, 22081, 21099, 20062, 19050, 17907, 16784, 15193, 14031, 12943, 11813, 10478, 9368, 8145, 7044, 5897, 4972, 3979]
def cells():
    a, sys.argv = sys.argv, ['coverage.py']
    with contextlib.redirect_stdout(io.StringIO()): N = runpy.run_path(f'{G}/tools/coverage.py')
    sys.argv = a; t = [t for (c, u, v), t in zip(N['raw'], N['typ']) if v - u >= 30 and t != 434]
    return [(c, y0, y1, t) for (c, y0, y1), t in zip(N['C86'], t)]
def tracks(job):
    import latchnets86 as N; F = N.F; c, y0, y1 = job; x = CC[c]; R = []      # wires: stitch net, row, x range inside the cell
    for n, s in F.S.items():
        e = s['ext']
        t0, t1 = max(y0 - 12, e[1] + 10), min(y1 + 12, e[3] - 10)                # a photo may show only a part of a tall cell
        if t1 - t0 < min(40, y1 - y0): continue
        lo, hi = max(x - 188, e[0] + 10), min(x + 188, e[2] - 10)                 # column 16 lies on a seam: each photo shows a part of it
        if hi - lo < 120: continue
        ya, yb = (int((y - s['oy']) * s['PH']) for y in (t0, t1)); xs = ((np.arange(lo, hi, 4) - s['ox']) * s['PH']).astype(int); w = s['Hl'][ya:yb][:, xs]
        for h in np.unique(w):
            if not h: continue
            p, q = np.nonzero(w == h)
            if len(np.unique(q)) < 7: continue
            r = int(s['root'][h]); N.close(n, r); R.append((n, r, t0 + float(np.median(p)) / s['PH'], lo + 4 * int(q.min()), lo + 4 * int(q.max())))
    g = collections.defaultdict(list); [g[N.find(N.key(n, r))].append((n, int(r))) for n, r in N._done]
    seg = {k: [tuple(map(float, t[1:])) + (t[0],) for n, r in v for t in F.segs(n, r)] for k, v in g.items()}
    return job, R, [(sorted({f'{n}:{r}' for n, r in v}), sorted(set(seg[k]))) for k, v in g.items()]
if __name__ == '__main__':
    out, B = sys.argv[1], [tuple(map(int, a.split(':'))) for a in sys.argv[2:]]; A = cells()
    C = sorted((c, round(y0), round(y1), t) for c, y0, y1, t in A if any(c == b[0] and y1 > b[1] and y0 < b[2] for b in B))
    z = np.load(f'{G}/tiles86/vias_all.npz')['v']; z = z[z[:, 2] > .15]
    def via(c, y, a, b):
        w = z[(abs(z[:, 1] - y) <= 10) & (z[:, 0] >= max(a, CC[c] - 160)) & (z[:, 0] <= min(b, CC[c] + 160))]; return float(w[:, 2].max()) if len(w) else 0.
    par = {}
    def fd(a):
        par.setdefault(a, a)
        while par[a] != a: a = par[a]
        return a
    with Pool(8) as p: J = p.map(tracks, [c[:3] for c in C], chunksize=max(1, len(C) // 24))
    SG = collections.defaultdict(set)
    for _, _, g in J:
        for K, s in g:
            for k in K: par[fd(k)] = fd(K[0])
    for _, _, g in J:
        for K, s in g: SG[fd(K[0])].update(s)
    name, used = {}, collections.Counter()
    def nm(k):
        if k not in name:
            c, a, b, d = max(sorted(SG[k]), key=lambda s: s[2] - s[1]); q = f'{d}{round(c)}'; used[q] += 1; name[k] = q + ('' if used[q] == 1 else '_%d' % used[q])
        return name[k]
    bt = collections.defaultdict(list); [bt[t].append((c, y0, y1)) for c, y0, y1, t in A]; W = []
    for (job, R, _), (c, y0, y1, t) in zip(J, C):
        m = []                                                                       # one line per wire and row, stitches merged
        for n, r, y, a, b in sorted(R, key=lambda q: q[2]):
            k = fd(f'{n}:{r}')
            for q in m:
                if q[0] == k and abs(q[1] - y) < 12: q[2] = min(q[2], a); q[3] = max(q[3], b); break
            else: m.append([k, y, a, b])
        for k, y, a, b in m:
            W.append([c, y0, y1, t, round(y), round(y - y0), round(a - CC[c]), round(b - CC[c]), round(via(c, y, a, b), 2), nm(k), round(sum(s[2] - s[1] for s in SG[k]))])
    w = csv.writer(open(out, 'w')); w.writerow('column y0 y1 type row offset from to via net length'.split()); w.writerows(W); json.dump({nm(k): sorted(SG[k]) for k in name}, open(out[:-4] + '.json', 'w'))
    print(len(C), 'cells,', len(W), 'wires on rows,', len({w[9] for w in W}), 'nets')
