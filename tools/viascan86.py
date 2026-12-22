# Dense via-pad scan: every via pad in every traced stitch, scored by the viaclf86 model.
# Candidates = local maxima of template NCC (>= NCCMIN) on the half-scale stitch. Output: tiles86/vias_all.npz
# (mx, my, p, ncc, stitch index), metal coordinates; duplicates in stitch overlaps are kept.
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import viaclf86 as V
from scipy import ndimage as nd
from scipy.signal import oaconvolve
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
G = V.G; NCCMIN = float(os.environ.get('NCCMIN', 0.55))
ST = ['strip22e', 'west22', 'westW', 'south22', 'eastA', 'eastB', 'northW', 'w1n', 'w1s', 'w2n', 'w2s', 'w3n', 'w3s']
rows = []
for si, n in enumerate(ST):
    ox, oy = np.load(f'{G}/tiles86/{n}_nets.npz')['origin']
    g = np.asarray(Image.open(f'{G}/tiles86/{n}.png').convert('L').reduce(2), np.float32)
    hp = nd.gaussian_filter(g, 1) - nd.gaussian_filter(g, 3); T = V.VT; N = T.size
    num = oaconvolve(hp, T[::-1, ::-1], mode='valid')
    box = np.ones(T.shape, np.float32)
    m = oaconvolve(hp, box, mode='valid'); s2 = oaconvolve(hp * hp, box, mode='valid')
    cc = num / np.sqrt(np.maximum(s2 - m * m / N, 1e-3 * N))
    pk = (cc == nd.maximum_filter(cc, 13)) & (cc >= NCCMIN); ys, xs = np.nonzero(pk); k = 0
    for y, x in zip(ys, xs):
        cy, cx = y + 16, x + 16
        if not (20 <= cy < g.shape[0] - 20 and 20 <= cx < g.shape[1] - 20): continue
        f = np.array([cc[y, x]] + V._feats(g[cy - 20:cy + 21, cx - 20:cx + 21], 20, 20)); z = (f - V.MU) / V.SG
        p = 1 / (1 + np.exp(-(np.r_[z, 1] @ V.W_))); rows.append((ox + cx / 1.26, oy + cy / 1.26, p, cc[y, x], si)); k += p >= .7
    print(n, 'candidates', len(ys), 'p>=0.7', k, flush=True)
np.savez(f'{G}/tiles86/vias_all.npz', v=np.array(rows, np.float64), st=ST)
