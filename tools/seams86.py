# Position differences between overlapping stitches: position in b = position in a + (dx,dy), fitted linearly over the overlap.
# Matches windows of the metal images themselves (normalised cross-correlation). Output: tiles86/seams.json, used by followx86.py.
import os, sys, json, itertools, numpy as np
for q in ('OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(q, '1')
from multiprocessing import get_context
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ST = ['strip22e', 'west22', 'westW', 'south22', 'eastA', 'eastB', 'northW', 'w1n', 'w1s', 'w2n', 'w2s', 'w3n', 'w3s']
O = {l.split()[0]: (int(l.split()[1]), int(l.split()[2])) for l in open(f'{G}/tiles86/stitch_origins.txt') if l.strip() and l[0] != '#'}
R = 40     # search radius, metal px
def load(n):
    im = Image.open(f'{G}/tiles86/{n}.png').convert('L'); return n, np.asarray(im.resize((int(im.width / 2.52), int(im.height / 2.52)), Image.BOX))
def ncc(P, Q):
    h, w = P.shape; P = P - P.mean(); s = (Q.shape[0], Q.shape[1]); F = np.fft.rfft2
    num = np.fft.irfft2(F(Q) * np.conj(F(P, s)), s)[:s[0] - h + 1, :s[1] - w + 1]
    I = lambda a: np.pad(a.cumsum(0).cumsum(1), ((1, 0), (1, 0))); box = lambda c: c[h:, w:] - c[:-h, w:] - c[h:, :-w] + c[:-h, :-w]
    v = box(I(Q * Q)) - box(I(Q)) ** 2 / (h * w); return num / np.sqrt(np.maximum(v, 1e-6) * (P * P).sum())
def pair(ab):
    a, b = ab; A, B = IM[a], IM[b]; (ax, ay), (bx, by) = O[a], O[b]
    x0, y0, x1, y1 = max(ax, bx) + 6, max(ay, by) + 6, min(ax + A.shape[1], bx + B.shape[1]) - 6, min(ay + A.shape[0], by + B.shape[0]) - 6
    if x1 - x0 < 60 or y1 - y0 < 60: return ab, None
    rx, ry = (min(R, (d - 1) // 4) for d in (x1 - x0, y1 - y0)); w, h = min(400, x1 - x0 - 2 * rx), min(400, y1 - y0 - 2 * ry); P = []
    for y in np.unique(np.linspace(y0 + ry, y1 - ry - h, 7).astype(int)):
        for x in np.unique(np.linspace(x0 + rx, x1 - rx - w, 7).astype(int)):
            p = A[y - ay:y - ay + h, x - ax:x - ax + w].astype(float); q = B[y - ry - by:y + ry + h - by, x - rx - bx:x + rx + w - bx].astype(float)
            if p.std() < 12: continue
            c = ncc(p, q); j, i = np.unravel_index(c.argmax(), c.shape); m = c.copy(); m[max(0, j - 8):j + 9, max(0, i - 8):i + 9] = -1
            P.append((x + w / 2, y + h / 2, i - rx, j - ry, c[j, i], c[j, i] - m.max(), i in (0, 2 * rx) or j in (0, 2 * ry)))
    P = np.array(P, float); good = P[(P[:, 4] > .9) & (P[:, 5] > .05) & (P[:, 6] == 0)] if len(P) else P
    if len(good) < 2: return ab, dict(n=len(P), good=len(good))
    X = np.c_[np.ones(len(good)), (good[:, 0] - x0) / 1000, (good[:, 1] - y0) / 1000]; k = np.ones(len(good), bool)
    if x1 - x0 < 1200 or len(good) < 6: X[:, 1] = 0
    if y1 - y0 < 1200 or len(good) < 6: X[:, 2] = 0
    for _ in range(4):
        cx, cy = (np.linalg.lstsq(X[k], good[k, i], rcond=None)[0] for i in (2, 3)); e = np.hypot(good[:, 2] - X @ cx, good[:, 3] - X @ cy); k = e < max(3, 3 * np.median(e[k]))
    return ab, dict(n=len(P), good=len(good), kept=int(k.sum()), corr=round(float(np.median(good[:, 4])), 3), x0=int(x0), y0=int(y0), dx=[round(float(v), 3) for v in cx], dy=[round(float(v), 3) for v in cy], resid=round(float(np.median(e[k])), 2), worst=round(float(e[k].max()), 1))
if __name__ == '__main__':
    C = get_context('fork')
    with C.Pool(5) as P: IM = dict(P.map(load, ST, chunksize=1))
    with C.Pool(7) as P: res = P.map(pair, list(itertools.combinations(ST, 2)), chunksize=1)
    out = {f'{a}:{b}': v for (a, b), v in res if v}
    for k, v in out.items(): print(k, v)
    json.dump({k: v for k, v in out.items() if 'dx' in v}, open(f'{G}/tiles86/seams.json', 'w'), indent=0)
