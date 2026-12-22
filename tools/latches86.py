# Every type-149 latch on the die: found by matching its averaged metal along each cell column, then its pin nets.
# Output: cells86/latches.json. A pin's nets come from following the wire on its row, just outside the cell, both sides.
import sys, os, json, collections, numpy as np
for q in ('OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(q, '1')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import metalcells86 as M, acidcells86 as A
from multiprocessing import get_context
from scipy import ndimage as nd
V = M.V; G = M.G; K = 1.26; ix = json.load(open(f'{G}/cells86/metal/index.json'))
for k, v in ix['xc'].items(): n, c = k.split(':'); M.XC[(V.ST.index(n), int(c))] = tuple(v)
T = {t: A.metal(t)[25:-25] for t in (149, 328)}
# pin rows in the t149 frame, in metal px from the top of the 191-px cell (row pitch 34.9)
PIN = dict(D=(43 - 31.5) / K, C=(88 - 31.5) / K, CB=(131 - 31.5) / K, CLR=(175 - 31.5) / K); H149 = T[149].shape[0] / K; H328 = T[328].shape[0] / K
def scan(a):
    (j, ci), t = a; e = V.EXT[j]; ca, cb = M.XC[(j, ci)]; ys = np.arange(e[1] + 5, e[3] - 5, 1 / K); ys = ys[(ys > (8700 if ci < 9 else 2850)) & (ys < 22100)]
    cm = V.base(ci, ys) + ca + cb * (ys - 12000); xx = np.arange(-190, 190, 1 / K)[60:-60]
    if cm.min() - 190 < e[0] or cm.max() + 190 > e[2]: return []
    S = nd.map_coordinates(M.IM[j].astype(np.float32), [np.repeat(((ys - e[1]) * K)[:, None], len(xx), 1), (cm[:, None] + xx - e[0]) * K], order=1); B = M.hp(S); out = []
    for f in (0, 1):
        w = M.hp(T[t][::-1] if f else T[t])[:, 60:60 + len(xx)]; B2 = B[:, :w.shape[1]]; h = w.shape[0]; w = (w - w.mean()) / np.linalg.norm(w - w.mean())
        F = lambda z: np.fft.rfft(z, B2.shape[0] + h, axis=0); num = np.fft.irfft((F(B2) * np.conj(F(w))).sum(1), B2.shape[0] + h)[:B2.shape[0] - h + 1]
        cs = np.r_[0, np.cumsum(B2.sum(1))]; c2 = np.r_[0, np.cumsum((B2 ** 2).sum(1))]; N = h * w.shape[1]; s = cs[h:] - cs[:-h]; q = c2[h:] - c2[:-h]; c = num / np.sqrt(np.maximum(q - s * s / N, 1e-6))
        for y in np.nonzero((c == nd.maximum_filter1d(c, 61)) & (c > .5))[0]: yc = ys[y] + h / 2 / K; out.append((ci, float(ys[y]), f, float(c[y]), float(V.base(ci, yc) + ca + cb * (yc - 12000)), t))
    return out
def dedup(L, d=60):
    L = sorted(L, key=lambda q: -q[3]); o = []
    for q in L:
        if all(q[0] != r[0] or abs(q[1] - r[1]) > d for r in o): o.append(q)
    return sorted(o)
def nets(a):
    import followx86 as F
    key, pts = a; segs = []
    for x, y in pts:
        for n in F.S:
            e = F.S[n]['ext']
            if e[0] + 8 < x < e[2] - 8 and e[1] + 8 < y < e[3] - 8:
                r = F.at(n, x, y, r=7, layer='H')
                if r is not None: segs.append((n, r))
                break
    return key, segs
if __name__ == '__main__':
    M.IM = [M.load(j) for j in range(len(V.ST))]
    with get_context('fork').Pool(8) as P: R = [q for r in P.map(scan, [(k, t) for k in M.XC for t in (149, 328)], chunksize=1) for q in r]
    L = dedup([q for q in R if q[5] == 149]); I = dedup([q for q in R if q[5] == 328], 40); h, b = np.histogram([q[3] for q in L], np.arange(.5, 1.01, .05)); print('t149 fit histogram', dict(zip(np.round(b, 2), h)))
    L = [q for q in L if q[3] >= .75]; I = [q for q in I if q[3] >= .75]; print('latches', len(L), 'inverters t328', len(I)); out = []
    for n, (ci, y, f, c, cm, _) in enumerate(L):
        rows = {p: y + (H149 - v if f else v) for p, v in PIN.items()}
        # the inverter sits at the end away from D
        inv = [q for q in I if q[0] == ci and abs((q[1] + H328 / 2) - (y - 40 if f else y + H149 + 40)) < 28]
        if inv: rows['Q'] = inv[0][1] + (18 / K if 0 else 0); rows['Q'] = inv[0][1] + 10 / K; rows['Q2'] = rows['Q'] + 70
        out.append(dict(id=n, col=ci, y=round(y), flip=f, fit=round(c, 2), cx=round(cm), inv=bool(inv), rows={k: round(v) for k, v in rows.items()}))
    print('with output inverter', sum(o['inv'] for o in out)); json.dump(out, open(f'{G}/cells86/latches.json', 'w'), indent=0)
    for o in out:
        if o['col'] == 4: print(o)
