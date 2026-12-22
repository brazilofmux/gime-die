# Cell pin maps from via pads (tiles86/vias_all.npz, made by viascan86.py), in cell coordinates.
# x is measured from each column's own two via port columns, so no acid<->metal x registration is needed.
# Test per type: copies with a via at (x, y) vs the same cells' columns with windows started at other real cell edges.
import numpy as np, json, os, sys, collections
from scipy import ndimage as nd
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 28708, 24298
J = lambda p: json.load(open(f'{G}/{p}'))
cols = J('tools/cols86_acid1.json'); fit = J('tools/acid86_to_metal.json'); cells = J('cells86/cells2.json'); tc = J('cells86/types_cells2.json')
PMIN = float(os.environ.get('PMIN', .5)); MINC = 6; NREP = 200; rng = np.random.default_rng(1)
z = np.load(f'{G}/tiles86/vias_all.npz'); v = z['v']; v = v[v[:, 2] >= PMIN]; ST = list(z['st'])
# drop duplicates from stitch overlaps (keep best p within 10 px)
from scipy.spatial import cKDTree
v = v[np.argsort(-v[:, 2])]; T = cKDTree(v[:, :2]); keep = np.ones(len(v), bool)
for a, b in T.query_pairs(12): keep[max(a, b)] = False
v = v[keep]; ext = [np.load(f'{G}/tiles86/{n}_nets.npz')['origin'] for n in ST]
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
sz = [Image.open(f'{G}/tiles86/{n}.png').size for n in ST]; EXT = [(o[0], o[1], o[0] + s[0] / 2.52, o[1] + s[1] / 2.52) for o, s in zip(ext, sz)]
def base(ci, my): cm = W - 1 - cols[ci][0]; return cm + fit['dx'][0] * cm + fit['dx'][1] * my + fit['dx'][2]
# per column, per y-block: centre offset from the port pair (template: peaks 285 apart)
off = {}
for ci in range(20):
    d = v[:, 0] - np.array([base(ci, y) for y in v[:, 1]]); h, _ = np.histogram(d, np.arange(-260, 261, 2)); h = nd.gaussian_filter1d(h.astype(float), 2)
    best = max((h[(c - s // 2 + 260) // 2] * h[(c + s // 2 + 260) // 2], c, s) for c in range(-50, 51, 2) for s in range(268, 305, 2)); off[ci] = best[1:]
print('column centre offset, port spacing:', off)
geom = []
for i, (ci, a, b) in enumerate(cells):
    y0 = H - 1 - b + fit['dy'][2]; y1 = H - 1 - a + fit['dy'][2]; cm = base(ci, (y0 + y1) / 2) + off[ci][0]
    ok = any(e[0] + 30 < cm - 170 and cm + 170 < e[2] - 30 and e[1] + 30 < y0 and y1 < e[3] - 30 for e in EXT); geom.append((ci, y0, y1, cm, ok))
VC = {}
for ci in range(20):
    d = v[:, 0] - np.array([base(ci, y) + off[ci][0] for y in v[:, 1]]); m = np.abs(d) < 170; o = np.argsort(v[m, 1]); VC[ci] = (v[m, 1][o], d[m][o])
def hits(ci, y0, h, vf, hf):
    Y, D = VC[ci]; a, b = np.searchsorted(Y, [y0 - 8, y0 + h + 8]); y = Y[a:b] - y0; d = D[a:b]
    return np.c_[-d if hf else d, h - y if vf else y]
def grid(sets, h):
    A = np.zeros((len(sets), int(h // 6) + 6, 58), bool)
    for k, s in enumerate(sets):
        if len(s): A[k, np.clip((s[:, 1] + 12) // 6, 0, A.shape[1] - 1).astype(int), ((s[:, 0] + 174) // 6).astype(int)] = True
    return nd.binary_dilation(A, np.ones((1, 3, 3), bool))          # +-9 px tolerance
if __name__ == '__main__':
    starts = collections.defaultdict(list); by = collections.defaultdict(list)
    for i, g in enumerate(geom):
        if g[4]: starts[g[0]].append(g[1]); by[tc['cl'][i]].append(i)
    out = {}; tot = sig = 0
    for t, ids in sorted(by.items(), key=lambda kv: -len(kv[1])):
        if len(ids) < MINC: continue
        h = float(np.median([geom[i][2] - geom[i][1] for i in ids])); f = [tc['flip'][i] for i in ids]
        if h < 40: continue
        A = grid([hits(geom[i][0], geom[i][1], h, q in (1, 3), q in (2, 3)) for i, q in zip(ids, f)], h).sum(0)
        nm = [grid([hits(geom[i][0], rng.choice(starts[geom[i][0]]), h, q in (1, 3), q in (2, 3)) for i, q in zip(ids, f)], h).sum(0).max() for _ in range(NREP)]
        thr = np.percentile(nm, 99); pins = []; B = A.astype(float) + nd.gaussian_filter(A.astype(float), 1) * .01
        while True:
            y, x = np.unravel_index(np.argmax(B), B.shape)
            if A[y, x] <= thr or B[y, x] <= 0: break
            pins.append((int(x * 6 - 171), int(y * 6 - 9), int(A[y, x]))); B[max(0, y - 3):y + 4, max(0, x - 3):x + 4] = 0
        tot += 1; sig += bool(pins); out[str(t)] = dict(n=len(ids), height=round(h), null99=float(thr), pins=pins)
        print(f't{t}: {len(ids)} copies h {h:.0f} chance {thr:.0f} pins(dx,y,n) {pins[:12]}')
    print(tot, 'types;', sig, 'with significant pins'); json.dump(out, open(f'{G}/cells86/viapins.json', 'w'), indent=1)
