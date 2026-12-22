# Clean metal picture of each cell type: average the 50x stitch crops of all its copies, in cell coordinates.
# x comes from the supply rails: each column's mean x profile is matched to a common one, in 500-px blocks, and
# fitted linearly in y per stitch. No column is mirrored (the rails keep their order), so left-right flips in the
# acid library are ignored; its up-down flips are only a starting point (about 20 of t149 are wrong).
# y comes from the acid cell list plus an offset per (stitch, column), linear in y, measured in pass 1 (wide
# search); pass 2 searches only +-NARROW metal px around it.
# Also a split-half check: the copies are halved at random and the two means correlated (high-pass).
# Output: cells86/metal/tN.npz (mean, med, sd, ids, shifts, cc) and cells86/metal/index.json. 1.26 px per metal px.
import sys, os, json, collections
for q in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(q, '1')
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import viapins86 as V
from scipy import ndimage as nd
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
G = V.G; OUT = f'{G}/cells86/metal'; K = 1.26; PAD = 25; HW = 190; MINC = int(os.environ.get('MINC', 4)); NARROW = 9
E0 = -20.     # constant y offset, acid cell list -> metal (metal px): the fit of upside-down copies peaks here (NOTES.md)
hp = lambda a: nd.gaussian_filter(a, 1.5) - nd.gaussian_filter(a, 12)
def load(j):
    return np.asarray(Image.open(f'{G}/tiles86/{V.ST[j]}.png').convert('L').reduce(2), np.uint8)
IM = None; XC = {}; REFP = None
def zp(p): q = nd.gaussian_filter1d(p, 2) - nd.gaussian_filter1d(p, 60); return (q - q.mean()) / (q.std() + 1e-9)
def _prof(j, ci, y, L=500, R=230):
    e = V.EXT[j]; cm = V.base(ci, y + L / 2)
    if cm - R - 2 < e[0] or cm + R + 2 > e[2]: return None
    a = IM[j][int((y - e[1]) * K):int((y + L - e[1]) * K)][::3]; p = np.median(a, 0)
    return np.interp((np.arange(-R, R) + cm - e[0]) * K, np.arange(len(p)), p)
def _al(p, ref, S=60):
    c = [np.corrcoef(np.roll(p, s)[S + 50:-S - 50], ref[S + 50:-S - 50])[0, 1] for s in range(-S, S + 1)]; k = int(np.argmax(c)); return k - S, c[k]
def columns():
    """XC[(stitch, column)] = (a, b): centre = base(ci, y) + a + b * (y - 12000)"""
    global REFP
    B = {}
    for ci in range(20):
        for j, e in enumerate(V.EXT):
            for y in np.arange(max(e[1] + 60, 8900 if ci < 9 else 3000), min(e[3] - 560, 21300), 250):
                p = _prof(j, ci, y)
                if p is not None: B[(j, ci, y + 250)] = zp(p)
    ref = np.mean([v for (j, c, y), v in B.items() if c == 4], 0)
    for _ in range(4):
        A = {k: _al(v, ref) for k, v in B.items()}; g = [k for k in B if A[k][1] > .7]; ref = zp(np.mean([np.roll(B[k], A[k][0]) for k in g], 0))
    w = nd.uniform_filter1d(ref, 32); L = np.argmax(w[90:180]) + 90; Q = np.argmax(w[280:370]) + 280; c0 = (L + Q) / 2 - 230; res = []
    for j, ci in {(k[0], k[1]) for k in B}:
        q = np.array([(k[2] - 12000, c0 - A[k][0]) for k in B if k[:2] == (j, ci) and A[k][1] > .6])
        if len(q) < 3: continue
        m = np.ones(len(q), bool); 
        for _ in range(4):
            b, a = np.polyfit(q[m, 0], q[m, 1], 1) if np.ptp(q[m, 0]) > 1500 and m.sum() > 4 else (0., np.median(q[m, 1])); d = np.abs(q[:, 1] - a - b * q[:, 0]); m = d < max(4, 2.5 * np.median(d))
            if m.sum() < 3: m = d <= np.median(d)
        XC[(j, ci)] = (a, b); res += list(d)
    print('column centres: %d (stitch, column) pairs; block residual median %.1f, p90 %.1f px; rail spacing %d' % (len(XC), np.median(res), np.percentile(res, 90), Q - L))
def place(i):
    """best stitch and column centre for cell i"""
    ci, y0, y1, _, _ = V.geom[i]; yc = (y0 + y1) / 2; best = None
    for j, e in enumerate(V.EXT):
        if (j, ci) not in XC: continue
        a, b = XC[(j, ci)]; cm = V.base(ci, yc) + a + b * (yc - 12000); m = min(cm - HW - e[0], e[2] - cm - HW, y0 - PAD - e[1], e[3] - y1 - PAD)
        if best is None or m > best[0]: best = (m, j, cm)
    return best if best and best[0] >= 2 else None
def crop(i, h, DY=None, dt=0.):
    q = place(i)
    if q is None: return None
    _, j, cm = q; ci, y0, y1, _, _ = V.geom[i]; dy = (E0, 0.) if DY is None else DY.get((j, ci), (E0, 0.)); dy = dy[0] + dy[1] * ((y0 + y1) / 2 - 12000) - dt * (-1 if V.tc['flip'][i] % 2 else 1)
    e = V.EXT[j]; f = V.tc['flip'][i] % 2; H = int(round((h + 2 * PAD) * K)); Wd = int(2 * HW * K)
    yy = ((y0 + y1) / 2 - h / 2 - PAD + dy - e[1]) * K; xx = (cm - HW - e[0]) * K
    iy, ix = int(np.floor(yy)), int(np.floor(xx)); a = IM[j][max(iy, 0):iy + H + 1, ix:ix + Wd + 1].astype(np.float32)
    if a.shape != (H + 1, Wd + 1) or (a == 0).mean() > .02: return None
    a = nd.shift(a, (iy - yy, ix - xx), order=1, mode='nearest')[:H, :Wd]
    if f in (1, 3): a = a[::-1]
    return (a - a.mean()) / (a.std() + 1e-6)
cor = lambda a, b: float(np.corrcoef(hp(a).ravel(), hp(b).ravel())[0, 1])
def fit(C, ry, rx, seeds=4, it=5, turn=True):
    """Average copies C. Each may turn upside down. Starts from single copies (a mean of mixed orientations is
    symmetric and cannot sort them out) and keeps the start with the best median fit."""
    ids = list(C); h, w = C[ids[0]].shape; win = np.outer(np.hanning(h) ** .5, np.hanning(w) ** .5).astype(np.float32)
    X = {(i, f): hp(C[i][::-1] if f else C[i]) * win for i in ids for f in (0, 1)}
    for k in X: X[k] = (X[k] - X[k].mean()) / (np.linalg.norm(X[k] - X[k].mean()) + 1e-9)
    F = {k: np.conj(np.fft.rfft2(v)) for k, v in X.items()}; ry = min(ry, h // 2 - 1)
    oy = np.r_[0:ry + 1, -ry:0]; ox = np.r_[0:rx + 1, -rx:0]
    def match(m, i):
        Fm = np.fft.rfft2(m); o = []
        for f in (0, 1) if turn else (0,):
            c = np.fft.irfft2(Fm * F[i, f], (h, w))[np.ix_(oy, ox)]; k = np.unravel_index(c.argmax(), c.shape); o.append((float(c[k]) - .02 * f, f, (int(oy[k[0]]), int(ox[k[1]]))))
        c, f, s = max(o); return c + .02 * f, f, s
    r = np.random.default_rng(0); best = None
    for sd in r.permutation(len(ids))[:seeds]:
        m = X[ids[sd], 0]
        for n in range(it):
            R = {i: match(m, i) for i in ids}; t = np.percentile([R[i][0] for i in ids], 40); g = [i for i in ids if R[i][0] >= t]
            m = np.mean([np.roll(X[i, R[i][1]], R[i][2], (0, 1)) for i in g], 0); m = m / np.linalg.norm(m)
        s = np.median([v[0] for v in R.values()]); best = max(best, (s, sd, R), key=lambda t: t[0]) if best else (s, sd, R)
    R = best[2]; fl = {i: R[i][1] for i in ids}; S = {i: R[i][2] for i in ids}
    if sum(fl.values()) * 2 > len(ids):                       # keep the acid library's orientation where possible
        fl = {i: 1 - fl[i] for i in ids}; S = {i: (-S[i][0], S[i][1]) for i in ids}
    g = [i for i in ids if R[i][0] >= np.median([v[0] for v in R.values()])]; c0 = np.median([S[i] for i in g], 0).round()   # centre on the median copy
    S = {i: (S[i][0] - c0[0], S[i][1] - c0[1]) for i in ids}
    Q = {i: nd.shift(C[i][::-1] if fl[i] else C[i], S[i], order=1, mode='nearest') for i in ids}
    return None, S, Q, {i: R[i][0] for i in ids}, fl
def pass1(a):
    t, ids, h = a; ids = list(np.random.default_rng(0).permutation(ids)[:30]); C = {i: c for i in ids if (c := crop(i, h)) is not None}
    if len(C) < MINC: return []
    m, S, Q, cc, fl = fit(C, 20, 8, seeds=3, it=4)
    sg = {i: -1 if (V.tc['flip'][i] + fl[i]) % 2 else 1 for i in C}
    return [((place(i)[1], V.geom[i][0]), (V.geom[i][1] + V.geom[i][2]) / 2, t, sg[i] * S[i][0] / K, cc[i], sg[i]) for i in C]
def pass2(a):
    t, ids, h, dy, dt = a; C = {i: c for i in ids if (c := crop(i, h, dy, dt)) is not None}
    if len(C) < MINC: return None
    m, S, Q, cc, fl = fit(C, int(NARROW * K), int(NARROW * K)); med = np.median(list(cc.values())); g = [i for i in C if cc[i] >= max(.35, .6 * med)]
    if len(g) < 3: return None
    q = np.array([Q[i] for i in g]); r = np.random.default_rng(0); sh = []
    for _ in range(5):
        p = r.permutation(len(g)); sh.append(cor(q[p[::2]].mean(0), q[p[1::2]].mean(0)))
    np.savez_compressed(f'{OUT}/t{t}.npz', mean=q.mean(0).astype(np.float16), med=np.median(q, 0).astype(np.float16), sd=q.std(0).astype(np.float16),
                        ids=g, allids=list(C), shifts=[S[i] for i in g], cc=[cc[i] for i in g], flip=[(V.tc['flip'][i] + fl[i]) % 2 for i in g], h=h, dt=dt)
    return t, dict(copies=len(C), used=len(g), height=round(h), cc=round(float(med), 2), split_half=round(float(np.mean(sh)), 2), turned=sum(fl[i] for i in g))
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); IM = [load(j) for j in range(len(V.ST))]; columns()
    by = collections.defaultdict(list)
    for i in range(len(V.geom)): by[V.tc['cl'][i]].append(i)
    jobs = [(t, ids, float(np.median([V.geom[i][2] - V.geom[i][1] for i in ids]))) for t, ids in by.items() if len(ids) >= MINC]
    jobs = [j for j in jobs if j[2] >= 40]
    import multiprocessing as mp
    with mp.get_context('fork').Pool(8) as P:
        R = [r for x in P.imap_unordered(pass1, jobs) for r in x]
        # types' own zero differs, so solve shift = column offset + type offset by medians, alternating
        R = [r for r in R if r[4] > .5]; D = {}; dt = collections.defaultdict(float); ks = {r[0] for r in R}
        for _ in range(25):
            for k in ks:
                q = np.array([(r[1] - 12000, r[3] - dt[r[2]] * r[5]) for r in R if r[0] == k]); a, b = float(np.median(q[:, 1])), 0.
                if len(q) >= 12 and np.ptp(q[:, 0]) > 3000:
                    m = np.abs(q[:, 1] - a) < 14; b, a = np.polyfit(q[m, 0], q[m, 1], 1) if m.sum() >= 8 else (b, a)
                D[k] = (float(a), float(b))
            pr = lambda r: D[r[0]][0] + D[r[0]][1] * (r[1] - 12000)
            for t in {r[2] for r in R}: dt[t] = float(np.median([(r[3] - pr(r)) * r[5] for r in R if r[2] == t]))
        res = np.abs([r[3] - pr(r) - dt[r[2]] * r[5] for r in R]); print('y residual median %.1f, p90 %.1f metal px, n %d' % (np.median(res), np.percentile(res, 90), len(res)))
        D = {k: (E0 - a, -b) for k, (a, b) in D.items()}
        O = [r for r in P.imap_unordered(pass2, [j + (D, dt[j[0]]) for j in jobs]) if r]
    idx = {str(t): d for t, d in sorted(O, key=lambda q: -q[1]['copies'])}; json.dump(dict(xc={f'{V.ST[j]}:{c}': v for (j, c), v in XC.items()}, dy={f'{V.ST[j]}:{c}': v for (j, c), v in D.items()}, types=idx), open(OUT + '/index.json', 'w'), indent=1)
    for t, d in idx.items(): print('t' + t, d)
    print(len(jobs), 'candidate types,', len(idx), 'averaged')
