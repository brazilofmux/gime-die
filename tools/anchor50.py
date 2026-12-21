# Tie a mosaic50 solution to gime86metal.tif coordinates.
# Each archive's frames are assembled into a low-res mosaic (metal/2) and correlated with the metal image
# (g2 = metal/2) to get that archive's shift. Archives joined by cross-archive pairs move together: one
# translation per connected group, one global scale (about the strip centre) for all.
# usage: anchor50.py pos.json out.json      (reads pos.json.pairs.json for the archive links)
import sys, os, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cellsim import ncc_map
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = 2.52; QW, QH = 1560, 1040; S = 2.0; M = 220
g2 = np.load(G + '/tiles86/g2.npy', mmap_mode='r')
pos = {tuple(map(int, k.split(','))): v for k, v in json.load(open(sys.argv[1])).items()}
pairs = json.load(open(sys.argv[1] + '.pairs.json'))
arcs = sorted(set(a for a, i in pos))
par = {a: a for a in arcs}
def f(a):
    while par[a] != a: a = par[a]
    return a
for ka, kb, *_ in pairs:
    a, b = int(ka.split(',')[0]), int(kb.split(',')[0])
    if a != b: par[f(a)] = f(b)
hp = lambda v: v - nd.gaussian_filter(v, 10)
fw, fh = int(QW / P / S), int(QH / P / S)
obs = []
for a in arcs:
    fr = {k: v for k, v in pos.items() if k[0] == a}
    xs = [v[0] for v in fr.values()]; ys = [v[1] for v in fr.values()]
    X0, Y0 = min(xs), min(ys); W = int((max(xs) - X0) / S) + fw + 1; H = int((max(ys) - Y0) / S) + fh + 1
    acc = np.zeros((H, W), np.float32); ws = np.zeros((H, W), np.float32)
    for (aa, i), (x, y) in fr.items():
        q = np.asarray(Image.open(f'{G}/tiles86/q/a{aa}/f{i:03d}.jpg').convert('L').resize((fw, fh), Image.BILINEAR), np.float32)
        X, Y = int(round((x - X0) / S)), int(round((y - Y0) / S))
        acc[Y:Y + fh, X:X + fw] += hp(q); ws[Y:Y + fh, X:X + fw] += 1
    full = ws > 0
    mean = acc / np.maximum(ws, 1)
    rows = np.nonzero(full.mean(1) > 0.9)[0]
    if len(rows) < 100: print('archive', a, 'too little coverage'); continue
    r0, r1 = rows[0], rows[-1]
    # split wide archives into sections ~2500 metal px wide, so scale and rotation have leverage in x too
    colsok = np.nonzero(full[r0:r1].mean(0) > 0.97)[0]
    if len(colsok) < 100: print('archive', a, 'too little coverage'); continue
    nsec = max(1, int((colsok[-1] - colsok[0]) * S / 2500))
    edges = np.linspace(colsok[0], colsok[-1], nsec + 1).astype(int)
    for c0, c1 in zip(edges[:-1], edges[1:]):
        if full[r0:r1, c0:c1].mean() < 0.97: continue
        t = mean[r0:r1, c0:c1]
        gx0 = int((X0 + c0 * S) / 2) - M; gy0 = int((Y0 + r0 * S) / 2) - M
        ref = hp(np.asarray(g2[max(gy0, 0):gy0 + t.shape[0] + 2 * M, max(gx0, 0):gx0 + t.shape[1] + 2 * M], np.float32))
        if ref.shape[0] <= t.shape[0] or ref.shape[1] <= t.shape[1]: continue
        cm = ncc_map(t - t.mean(), ref); k = np.unravel_index(np.argmax(cm), cm.shape)
        dx = (max(gx0, 0) + k[1]) * 2 - (X0 + c0 * S); dy = (max(gy0, 0) + k[0]) * 2 - (Y0 + r0 * S)
        cx = X0 + (c0 + c1) / 2 * S; cy = Y0 + (r0 + r1) / 2 * S
        obs.append((a, cx, cy, dx, dy, float(cm[k])))
        print(f'archive {a} (group {f(a)}) section x {cx:.0f}: shift ({dx:.1f}, {dy:.1f}) ncc {cm[k]:.3f}', flush=True)
def fit(obs):
    O = np.array([o[1:] for o in obs]); groups = sorted(set(f(o[0]) for o in obs)); gi = {g: n for n, g in enumerate(groups)}
    xc, yc = O[:, 0].mean(), O[:, 1].mean()
    # similarity about (xc, yc): unknowns s-1, theta, then (tx, ty) per group
    #   dx = (s-1)(x-xc) - theta (y-yc) + tx_g ;  dy = (s-1)(y-yc) + theta (x-xc) + ty_g
    A = np.zeros((2 * len(obs), 2 + 2 * len(groups))); b = np.zeros(2 * len(obs))
    for n, o in enumerate(obs):
        g = gi[f(o[0])]
        A[2 * n, 0] = o[1] - xc; A[2 * n, 1] = -(o[2] - yc); A[2 * n, 2 + 2 * g] = 1; b[2 * n] = o[3]
        A[2 * n + 1, 0] = o[2] - yc; A[2 * n + 1, 1] = o[1] - xc; A[2 * n + 1, 3 + 2 * g] = 1; b[2 * n + 1] = o[4]
    if os.environ.get('NOROT'): A[:, 1] = 0            # rotation not fitted (use deskew50 with measured wire tilt)
    if os.environ.get('FIXSCALE'):                     # scale known from neighbouring regions: fit shifts only
        s0 = float(os.environ['FIXSCALE']) - 1
        b = b - A[:, 0] * s0; A[:, 0] = 0
    x, *_ = np.linalg.lstsq(A, b, rcond=None)
    r = (b - A @ x).reshape(-1, 2)
    if os.environ.get('FIXSCALE'): x[0] = float(os.environ['FIXSCALE']) - 1
    return x, gi, xc, yc, np.hypot(r[:, 0], r[:, 1])
use = [o for o in obs if o[5] >= float(os.environ.get('NCCMIN', 0.07))]
for it in range(5):
    x, gi, xc, yc, r = fit(use)
    worst = int(np.argmax(r))
    if r[worst] <= 25 or len(use) <= 4: break
    print(f'dropping archive {use[worst][0]} (residual {r[worst]:.0f})'); use.pop(worst)
s = 1 + x[0]; th = x[1]
print(f'scale {s:.5f} rotation {np.degrees(th):.3f} deg; groups', {g: (round(float(x[2 + 2 * n]), 1), round(float(x[3 + 2 * n]), 1)) for g, n in gi.items()},
      '; residuals', [(o[0], round(float(v), 1)) for o, v in zip(use, r)])
missing = [a for a in arcs if f(a) not in gi]
if missing: print('WARNING: archives with no anchored group (left unshifted):', missing)
out = {}
for (a, i), (px, py) in pos.items():
    g = gi.get(f(a))
    tx, ty = (x[2 + 2 * g], x[3 + 2 * g]) if g is not None else (0.0, 0.0)
    # a frame's top-left moves like any point; the frame image itself must also be scaled by s and rotated by th
    ux, uy = px - xc, py - yc
    out[f'{a},{i}'] = [round(xc + ux + (s - 1) * ux - th * uy + tx, 2), round(yc + uy + (s - 1) * uy + th * ux + ty, 2)]
json.dump(out, open(sys.argv[2], 'w')); json.dump({'scale': s, 'rotation_rad': th}, open(sys.argv[2] + '.scale.json', 'w'))
