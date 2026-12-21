# Via confidence at a metal point, from a stitch: logistic model (tools/via86_clf.json) trained on hand-labelled
# crops (tiles86/via_cands.json + via_labels.json). Searches +-SEARCH metal px for the best-scoring position.
# usage as a module: score(stitch_img, origin, mx, my) -> (prob, mx_best, my_best); CLI: viaclf86.py stitch x,y ...
import sys, os, json, numpy as np
from scipy import ndimage as nd
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = json.load(open(f'{G}/tools/via86_clf.json')); W_ = np.array(M['w']); MU = np.array(M['mu']); SG = np.array(M['sg'])
VT = np.load(f'{G}/tools/via86_template_hp.npy'); VT = VT - VT.mean(); VT /= np.linalg.norm(VT)
yy, xx = np.mgrid[-16:17, -16:17]; RR = np.hypot(yy, xx); ANG = np.arctan2(yy, xx)
def _feats(g, y, x):
    gs = nd.gaussian_filter(g, 0.8); P = gs[y - 16:y + 17, x - 16:x + 17]
    pr = [P[(RR >= a) & (RR < a + 1.5)].mean() for a in np.arange(0, 15, 1.5)]
    pk = max(pr[3:8]); om = (RR >= 10.5) & (RR < 13.5); outer = P[om]
    sect = [outer[((ANG[om] - a + np.pi) % (2 * np.pi) - np.pi) ** 2 < (np.pi / 8) ** 2].mean() for a in np.arange(-np.pi, np.pi, np.pi / 4)]
    sd = P.std() + 1e-6
    return [(pk - pr[0]) / sd, (pk - outer.mean()) / sd, (pk - np.percentile(outer, 25)) / sd, (pk - outer.min()) / sd,
            sum(s < pk - 15 for s in sect) / 8, (pr[0] - P.mean()) / sd]
def score_g(g, y, x, search):
    """g: half-scale image (1.26 px per metal px); (y, x) in g; search radius in g px"""
    r = search + 24; w = g[y - r:y + r + 1, x - r:x + r + 1]
    if w.shape != (2 * r + 1, 2 * r + 1): return 0.0, y, x
    hp = nd.gaussian_filter(w, 1) - nd.gaussian_filter(w, 3); best = (-9, 0, 0)
    for dy in range(-search, search + 1):
        for dx in range(-search, search + 1):
            p = hp[r + dy - 16:r + dy + 16, r + dx - 16:r + dx + 16]; p = p - p.mean()
            v = float((p * VT).sum() / (np.linalg.norm(p) + 1e-9))
            if v > best[0]: best = (v, dy, dx)
    ncc, dy, dx = best
    f = np.array([ncc] + _feats(g, y + dy, x + dx)); z = (f - MU) / SG
    return float(1 / (1 + np.exp(-(np.r_[z, 1] @ W_)))), y + dy, x + dx
_cache = {}
def score(stitch, mx, my, search_metal=None):
    if search_metal is None: search_metal = M.get('search_g', 10) / 1.26
    if stitch not in _cache:
        z = np.load(f'{G}/tiles86/{stitch}_nets.npz'); _cache[stitch] = (Image.open(f'{G}/tiles86/{stitch}.png'), z['origin'])
    im, (ox, oy) = _cache[stitch]; cx, cy = (mx - ox) * 2.52, (my - oy) * 2.52; s = int(round(search_metal * 1.26)); R = 2 * (s + 30)
    if cx - R < 0 or cy - R < 0 or cx + R > im.width or cy + R > im.height: return None
    g = np.asarray(im.crop((int(cx - R), int(cy - R), int(cx + R), int(cy + R))).reduce(2), np.float32)
    c = g.shape[0] // 2; p, y, x = score_g(g, c, c, s)
    return p, mx + (x - c) / 1.26, my + (y - c) / 1.26
if __name__ == '__main__':
    st = sys.argv[1]
    for a in sys.argv[2:]:
        mx, my = map(float, a.split(',')); r = score(st, mx, my)
        print(a, 'outside stitch' if r is None else f'p={r[0]:.2f} at ({r[1]:.0f},{r[2]:.0f})')
