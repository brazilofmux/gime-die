# Transistor-level (acid1) average of a cell type in the same frame as cells86/metal/tN.npz: same copies, same
# up-down orientation, turned 180 deg to the metal view, 1.26 px per metal px.
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy import ndimage as nd
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = 1.26; PAD = 25; HW = 190
cells = json.load(open(f'{G}/cells86/cells2.json')); hp = lambda a: nd.gaussian_filter(a, 1.2) - nd.gaussian_filter(a, 8)
_c = {}
def acid(t, n=40):
    """(mean acid image, copies used, median fit); each copy is aligned to a sharp one by +-12 px"""
    z = np.load(f'{G}/cells86/metal/t{t}.npz'); h = float(z['h']); shp = z['mean'].shape; L = []
    for i, f in list(zip(z['ids'], z['flip']))[:n]:
        ci, a, b = cells[i]
        if ci not in _c: _c[ci] = np.load(f'{G}/cells86/col{ci:02d}.npy', mmap_mode='r')
        c = _c[ci]; y0 = (a + b) / 2 - 2300 - h / 2 - PAD + float(z['dt']) * (-1 if f else 1)
        yy, xx = np.mgrid[0:shp[0], 0:shp[1]]; Y = y0 + yy / K; X = 270 - HW + xx / K
        lo = int(max(Y.min() - 2, 0)); q = np.asarray(c[lo:int(Y.max()) + 3], np.float32); q = q.mean(2) if q.ndim == 3 else q
        m = nd.map_coordinates(q, [Y - lo, X], order=1, mode='nearest')[::-1, ::-1]; L.append(m[::-1] if f else m)
    X = np.array([(lambda v: v / np.linalg.norm(v))(hp(a)) for a in L]); F = np.fft.rfft2(X); m = X[np.argmax((X.reshape(len(X), -1) @ X.reshape(len(X), -1).T).sum(0))]
    for _ in range(4):
        S = []
        for k in range(len(L)):
            c = np.fft.fftshift(np.fft.irfft2(np.fft.rfft2(m) * np.conj(F[k]), shp)); cy, cx = shp[0] // 2, shp[1] // 2; w = c[cy - 15:cy + 16, cx - 15:cx + 16]
            p = np.unravel_index(w.argmax(), w.shape); S.append((w.max(), p[0] - 15, p[1] - 15))
        th = np.percentile([s[0] for s in S], 40); m = np.mean([np.roll(X[k], S[k][1:], (0, 1)) for k in range(len(L)) if S[k][0] >= th], 0); m /= np.linalg.norm(m)
    g = [k for k in range(len(L)) if S[k][0] >= th]; c0 = np.median([S[k][1:] for k in range(len(L)) if S[k][0] >= th], 0).round().astype(int)   # centre on the median copy
    return np.mean([np.roll(L[k], np.array(S[k][1:]) - c0, (0, 1)) for k in g], 0), len(g), float(np.median([s[0] for s in S]))
def metal(t):
    """averaged metal picture of type t, centred on its median copy """
    z = np.load(f'{G}/cells86/metal/t{t}.npz'); return z['mean'].astype(np.float32)
