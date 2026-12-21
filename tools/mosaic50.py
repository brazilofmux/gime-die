# Frame-to-frame registration of the 1986 50x quarter frames, solved with a stage-grid model.
#
# usage: mosaic50.py x0 y0 x1 y1 out.json
#   x0..y1  metal-coordinate box; every quarter frame touching it is included
# Output: out.json = {"a,i": [fx, fy]} (metal coords of each frame's top-left; feed to stitch50.py via POS=),
#         out.json.pairs.json = accepted pair measurements, out.json.model.json = per-archive grid parameters.
#
# Why a grid model: inside one archive the stage stepped on a regular grid (to about 1-3 metal px), so each
# archive is described by an offset plus a column-step and a row-step vector (6 numbers, which also absorb
# a slight rotation). Each frame gets a small, regularised correction on top. Archives are tied together by
# cross-archive pairs.
#
# Pair measurement (both kinds): a template cut from frame A is found in frame B by FFT NCC; with the
# template's origin (tx, ty) in A and the match (bx, by) in B, B - A = ((tx - bx), (ty - by)) / P metal px.
#   same-archive neighbours: template = predicted overlap shrunk by SEARCH, searched +-SEARCH
#   vertical neighbours (same or different archive; the stage can jump between rows): template = a thin
#                            strip along A's edge facing B, searched widely in B's facing
#                            edge (archive offsets in reg50.json can be off by tens of px)
# Pairs whose peak is weak or not unique are skipped; pairs that disagree with the solve are dropped and the
# solve repeated.
import sys, os, glob, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import lsqr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cellsim import ncc_map

G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = 1.26; P = 2 * K; QW, QH = 1560, 1040
CX, RY = 604 / K, 408 / K                          # nominal column and row steps, metal px
SEARCH = int(os.environ.get('SEARCH', 40))         # same-archive search, quarter px
XS, STRIP, DEPTH = 520, 60, 760
XT = int(os.environ.get('XT', 320))                # strip-matcher template margin (max x slide), quarter px
S2 = 120                                           # cross-archive search when the overlap is large (quarter px)                   # cross-archive: x search, template strip height, search depth (quarter px)
VMIN = float(os.environ.get('VMIN', 0.25)); SEPMIN = float(os.environ.get('SEPMIN', 0.03))
MINLINK = int(os.environ.get('MINLINK', 3))         # an archive boundary needs this many agreeing cross pairs
LAM = float(os.environ.get('LAM', 0.3))            # weight pulling per-frame corrections to 0
x0, y0, x1, y1 = map(float, sys.argv[1:5]); out = sys.argv[5]
reg = {int(k): v for k, v in json.load(open(G + '/tiles86/reg50.json')).items()}

def nominal(a, i):
    r, c = divmod(i, 57); mx, my = reg[a][:2]
    return mx + CX * (56 - c), my + RY * (4 - r)

frames = {}
for a in sorted(reg):
    for f in sorted(glob.glob(f'{G}/tiles86/q/a{a}/*.jpg')):
        i = int(os.path.basename(f)[1:4]); fx, fy = nominal(a, i)
        if fx > x1 + 100 or fx + QW / P < x0 - 100 or fy > y1 + 100 or fy + QH / P < y0 - 100: continue
        frames[(a, i)] = (fx, fy, f)
keys = sorted(frames)
print(len(keys), 'frames in', sorted(set(a for a, i in keys)), flush=True)

flats = {}
def flat(a):
    if a not in flats:
        fs = sorted(glob.glob(f'{G}/tiles86/q/a{a}/*.jpg'))
        st = np.array([np.asarray(Image.open(f).convert('L').resize((390, 260)), np.float32) for f in fs])
        fl = nd.gaussian_filter(np.median(st, 0), 6); fl /= fl.mean()
        flats[a] = np.asarray(Image.fromarray(fl).resize((QW, QH), Image.BILINEAR), np.float32)
    return flats[a]
cache = {}
def img(k):
    if k not in cache:
        if len(cache) > 80: cache.pop(next(iter(cache)))
        q = np.asarray(Image.open(frames[k][2]).convert('L'), np.float32) / flat(k[0])
        cache[k] = q - nd.gaussian_filter(q, 8)
    return cache[k]

def find(A, tb, B, sb):
    """Template A[tb] searched in B[sb]; returns (d_x, d_y) = B - A in quarter px, peak, separation."""
    ty0, ty1, tx0, tx1 = tb; sy0, sy1, sx0, sx1 = [int(v) for v in sb]
    sy0, sx0 = max(sy0, 0), max(sx0, 0); sy1, sx1 = min(sy1, QH), min(sx1, QW)
    t = A[ty0:ty1, tx0:tx1]; s = B[sy0:sy1, sx0:sx1]
    if t.size == 0 or s.shape[0] <= t.shape[0] or s.shape[1] <= t.shape[1] or t.std() < 1e-3: return None
    c = ncc_map(t - t.mean(), s)
    k = np.unravel_index(np.argmax(c), c.shape); v = float(c[k])
    c[max(k[0] - 10, 0):k[0] + 11, max(k[1] - 10, 0):k[1] + 11] = -1
    return tx0 - (sx0 + k[1]), ty0 - (sy0 + k[0]), v, v - float(c.max())

def measure(ka, kb):
    ax, ay = frames[ka][0] * P, frames[ka][1] * P; bx, by = frames[kb][0] * P, frames[kb][1] * P
    ex, ey = bx - ax, by - ay                       # predicted B - A, quarter px
    if ka[0] == kb[0] and abs(ey) < QH / 2:   # same-archive horizontal neighbours: overlap matcher
        ox0, oy0 = max(0, ex), max(0, ey); ox1, oy1 = min(QW, QW + ex), min(QH, QH + ey)   # overlap in A coords
        if ox1 - ox0 < 2 * SEARCH + 60 or oy1 - oy0 < 2 * SEARCH + 60: return None
        tb = (int(oy0 + SEARCH), int(oy1 - SEARCH), int(ox0 + SEARCH), int(ox1 - SEARCH))
        sb = (tb[0] - ey - SEARCH, tb[1] - ey + SEARCH, tb[2] - ex - SEARCH, tb[3] - ex + SEARCH)
    elif ka[0] != kb[0] and QH - abs(ey) > 2 * S2 + 80 and QW - abs(ex) > 2 * S2 + 80:   # large overlap (e.g. archives 3/4): overlap matcher, wider search
        ox0, oy0 = max(0, ex), max(0, ey); ox1, oy1 = min(QW, QW + ex), min(QH, QH + ey)
        tb = (int(oy0 + S2), int(oy1 - S2), int(ox0 + S2), int(ox1 - S2))
        sb = (tb[0] - ey - S2, tb[1] - ey + S2, tb[2] - ex - S2, tb[3] - ex + S2)
    else:
        if abs(ex) > QW / 2: return None
        # template: the predicted horizontal overlap, kept XT px clear of A's sides so that it can slide +-XT in x
        # inside B (a template as wide as the frame can only slide as far as its margins, whatever XS says)
        ox0, ox1 = max(max(0, ex) + 80, XT), min(min(QW, QW + ex) - 80, QW - XT)
        if ox1 - ox0 < 300: return None
        if ey > 0:   # B below A: A's bottom strip, B's top band
            tb = (QH - STRIP - 6, QH - 6, int(ox0), int(ox1)); sb = (0, DEPTH, ox0 - ex - XS, ox1 - ex + XS)
        else:        # B above A: A's top strip, B's bottom band
            tb = (6, STRIP + 6, int(ox0), int(ox1)); sb = (QH - DEPTH, QH, ox0 - ex - XS, ox1 - ex + XS)
    m = find(img(ka), tb, img(kb), sb)
    if m is None: return None
    dx, dy, v, sep = m
    return dx / P, dy / P, v, sep

pairs = []; cross_tried = 0
for n, ka in enumerate(keys):
    for kb in keys[n + 1:]:
        dxn, dyn = frames[kb][0] - frames[ka][0], frames[kb][1] - frames[ka][1]
        if abs(dxn) > QW / P - 40 or abs(dyn) > QH / P + 60: continue
        cross_tried += ka[0] != kb[0]
        m = measure(ka, kb)
        if m is None: continue
        dx, dy, v, sep = m
        if os.environ.get('DEBUG') and ka[0] != kb[0]: print('cross', ka, kb, 'pred', round(dxn, 1), round(dyn, 1), 'meas', round(dx, 1), round(dy, 1), 'v', round(v, 3), 'sep', round(sep, 3))
        if os.environ.get('DEBUGV') and ka[0] == kb[0] and abs(dyn) > 100: print('vert', ka, kb, 'pred', round(dxn, 1), round(dyn, 1), 'meas', round(dx, 1), round(dy, 1), 'v', round(v, 3), 'sep', round(sep, 3))
        if v < VMIN or sep < SEPMIN: continue
        pairs.append((ka, kb, dx, dy, v, sep))
    if n % 40 == 0: print(n, len(pairs), flush=True)
print('pairs', len(pairs), 'cross-archive accepted', sum(p[0][0] != p[1][0] for p in pairs), 'of', cross_tried, flush=True)

arcs = sorted(set(a for a, i in keys)); ai = {a: n for n, a in enumerate(arcs)}; fi = {k: n for n, k in enumerate(keys)}
rws = sorted(set((a, i // 57) for a, i in keys)); ri = {r: n for n, r in enumerate(rws)}
NA = len(arcs); NR = len(rws); NF = len(keys)
# Model per axis: pos = rowoff[a, r] + (56 - c) * colstep[a] + frame[k]. Each stage row is its own sweep, so it
# gets its own offset (the stage can jump between rows, as it does inside archive 7); columns share one step.
def solve(pairs):
    res = []
    for ax in (0, 1):
        n = NR + NA + NF; rows = len(pairs) + NF + NR + NA
        M = lil_matrix((rows, n)); b = np.zeros(rows)
        def coef(k, w, r):
            a, i = k; rr, cc = divmod(i, 57)
            M[r, ri[(a, rr)]] += w; M[r, NR + ai[a]] += w * (56 - cc); M[r, NR + NA + fi[k]] += w
        for r, (ka, kb, dx, dy, v, sep) in enumerate(pairs):
            w = min(v, 0.9) * min(sep * 8 + 0.3, 1)
            coef(kb, w, r); coef(ka, -w, r); b[r] = w * (dx if ax == 0 else dy)
        r = len(pairs)
        for k in keys: M[r, NR + NA + fi[k]] = LAM; r += 1
        for (a, rr) in rws:   # weak prior: row offset near the nominal grid
            M[r, ri[(a, rr)]] = 0.01; b[r] = 0.01 * (reg[a][0] if ax == 0 else reg[a][1] + RY * (4 - rr)); r += 1
        for a in arcs:
            M[r, NR + ai[a]] = 0.05; b[r] = 0.05 * (CX if ax == 0 else 0); r += 1
        res.append(lsqr(M.tocsr(), b, atol=1e-12, btol=1e-12, iter_lim=20000)[0])
    return res
def positions(sol):
    pos = {}
    for k in keys:
        a, i = k; rr, cc = divmod(i, 57)
        pos[k] = tuple(s[ri[(a, rr)]] + s[NR + ai[a]] * (56 - cc) + s[NR + NA + fi[k]] for s in sol)
    return pos

sol = solve(pairs)
for it in range(4):
    pos = positions(sol)
    res = np.array([np.hypot(pos[kb][0] - pos[ka][0] - dx, pos[kb][1] - pos[ka][1] - dy) for ka, kb, dx, dy, v, s in pairs])
    bad = res > max(3, 0 if it == 0 else 0)
    print(f'iter {it}: {len(pairs)} pairs, residual median {np.median(res):.2f} p95 {np.percentile(res, 95):.2f}, dropping {bad.sum()}', flush=True)
    if not bad.any(): break
    pairs = [p for p, b in zip(pairs, bad) if not b]; sol = solve(pairs)
pos = positions(sol)
cnt = {}
for ka, kb, *_ in pairs:
    if ka[0] != kb[0]: b2 = tuple(sorted((ka[0], kb[0]))); cnt[b2] = cnt.get(b2, 0) + 1
weak = [b2 for b2, n in cnt.items() if n < MINLINK]
if weak:
    print('dropping weak archive links', weak, flush=True)
    pairs = [p for p in pairs if tuple(sorted((p[0][0], p[1][0]))) not in weak]; sol = solve(pairs); pos = positions(sol)

links = {}
for ka, kb, *_ in pairs:
    if ka[0] != kb[0]: links[tuple(sorted((ka[0], kb[0])))] = links.get(tuple(sorted((ka[0], kb[0]))), 0) + 1
print('cross-archive links kept:', dict(sorted(links.items())))
print('archive boundaries with no link:', [(a, b) for a, b in zip(arcs, arcs[1:]) if (a, b) not in links])
for a in arcs:
    rs = [r for r in rws if r[0] == a]
    print(f'archive {a}: col step ({sol[0][NR + ai[a]]:.2f}, {sol[1][NR + ai[a]]:.2f}); row offsets ' +
          ' '.join(f'r{r[1]}:({sol[0][ri[r]]:.0f},{sol[1][ri[r]]:.0f})' for r in rs))
corr = np.hypot(np.array(sol[0][NR + NA:]), np.array(sol[1][NR + NA:]))
print(f'per-frame corrections: median {np.median(corr):.2f} max {corr.max():.2f} metal px')
json.dump({f'{a},{i}': [round(float(x), 2), round(float(y), 2)] for (a, i), (x, y) in pos.items()}, open(out, 'w'))
json.dump([[f'{ka[0]},{ka[1]}', f'{kb[0]},{kb[1]}', round(dx, 2), round(dy, 2), round(v, 3), round(s, 3)] for ka, kb, dx, dy, v, s in pairs], open(out + '.pairs.json', 'w'))
json.dump({'colstep': {a: [float(sol[0][NR + ai[a]]), float(sol[1][NR + ai[a]])] for a in arcs}, 'rowoff': {f'{a},{r}': [float(sol[0][ri[(a, r)]]), float(sol[1][ri[(a, r)]])] for a, r in rws}}, open(out + '.model.json', 'w'))
