# Dense shift map of a stitched 50x image against the whole-chip metal photo: finds bands that are drawn in the wrong place.
# usage: stitchmap86.py w1s [all]    prints runs of patches whose x (or y) shift differs from the local median by 12 px or more
# (metal - stitch: add the shift to a drawn position to get the true one)
import sys, os, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
from scipy import ndimage as nd
from scipy.signal import fftconvolve
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O = {l.split()[0]: (int(l.split()[1]), int(l.split()[2])) for l in open(f'{G}/tiles86/stitch_origins.txt') if l.strip() and l[0] != '#'}
n = sys.argv[1]; ox, oy = O[n]; im = Image.open(f'{G}/tiles86/{n}.png').convert('L'); W, H = int(im.width / 2.52), int(im.height / 2.52)
S = np.asarray(im.resize((W // 2, H // 2), Image.BOX), np.float32); g2 = np.load(f'{G}/tiles86/g2.npy', mmap_mode='r')
P = 60; rx0, ry0 = ox // 2 - P, oy // 2 - P; R = np.asarray(g2[ry0:ry0 + H // 2 + 2 * P, rx0:rx0 + W // 2 + 2 * P], np.float32)
hp = lambda v: nd.gaussian_filter(v, 0.8) - nd.gaussian_filter(v, 5)
S, R = hp(S), hp(R); hw, hh, M = 150, 22, 58                     # half-size pixels: patch 600 x 88 metal px, search +-116
ys = np.arange(hh, S.shape[0] - hh, 20); xs = np.arange(hw, S.shape[1] - hw + 1, 125); D = np.full((len(ys), len(xs), 3), np.nan)
for i, y in enumerate(ys):
    for j, x in enumerate(xs):
        t = S[y - hh:y + hh, x - hw:x + hw]
        if (np.abs(t) < 1e-3).mean() > .3 or y + P - hh - M < 0: continue
        r = R[y + P - hh - M:y + P + hh + M, x + P - hw - M:x + P + hw + M]
        if r.shape != (2 * (hh + M), 2 * (hw + M)): continue
        t = t - t.mean(); c = fftconvolve(r, t[::-1, ::-1], 'valid'); o = np.ones_like(t); m = fftconvolve(r, o, 'valid'); v = fftconvolve(r * r, o, 'valid') - m * m / t.size
        c = c / np.sqrt(np.maximum(v, 1e-3) * (t * t).sum()); k = np.unravel_index(np.argmax(c), c.shape); D[i, j] = (k[1] - M) * 2, (k[0] - M) * 2, c[k]
np.save(os.environ.get('CLAUDE_JOB_DIR', '/tmp') + f'/tmp/smap_{n}.npy', D)
ok = D[..., 2] > .35; print(n, 'patches', D[..., 0].size, 'good', int(ok.sum()), 'median shift', np.nanmedian(D[ok][:, 0]), np.nanmedian(D[ok][:, 1]))
for j, x in enumerate(xs):
    X = np.where(ok[:, j], D[:, j, 0], np.nan); Y = np.where(ok[:, j], D[:, j, 1], np.nan); run = []
    for i in range(len(ys) + 1):
        bad = False
        if i < len(ys) and ok[i, j]:
            w = slice(max(0, i - 25), i + 26); dx, dy = X[i] - np.nanmedian(X[w]), Y[i] - np.nanmedian(Y[w]); bad = max(abs(dx), abs(dy)) >= 12
        if bad: run.append((ys[i] * 2 + oy, dx, dy, D[i, j, 2]))
        elif run:
            if len(run) > 1 or 'all' in sys.argv: a = np.array(run); print(f'  x {ox + (x - hw) * 2}-{ox + (x + hw) * 2}  y {a[0, 0]:.0f}-{a[-1, 0]:.0f}  dx {np.median(a[:, 1]):+.0f} dy {np.median(a[:, 2]):+.0f}  match {np.median(a[:, 3]):.2f}  n {len(run)}')
            run = []
