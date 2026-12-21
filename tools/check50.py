# Local offsets of a stitch against the metal image at a grid of points: residual translation, scale and tilt.
# usage: check50.py stitch.png sx0 sy0 sx1 sy1 [step]        (stitch extent in metal px)
import sys, os, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cellsim import ncc_map
src = sys.argv[1]; sx0, sy0, sx1, sy1 = map(float, sys.argv[2:6]); step = int(sys.argv[6]) if len(sys.argv) > 6 else 1500
g2 = np.load('tiles86/g2.npy', mmap_mode='r'); B = Image.open(src)
hp = lambda v: nd.gaussian_filter(v, 1) - nd.gaussian_filter(v, 6)
R, M = 300, 160      # patch half-size and search, metal px
rows = []
for my in np.arange(sy0 + R + M, sy1 - R - M, step):
    for mx in np.arange(sx0 + R + M, sx1 - R - M, max(step, (sx1 - sx0 - 2 * R - 2 * M) / 2 + 1)):
        t = np.asarray(B.crop((int((mx - R - sx0) * 2.52), int((my - R - sy0) * 2.52), int((mx + R - sx0) * 2.52), int((my + R - sy0) * 2.52))).resize((R, R), Image.BILINEAR), np.float32)
        ref = np.asarray(g2[int(my - R - M) // 2:int(my + R + M) // 2, int(mx - R - M) // 2:int(mx + R + M) // 2], np.float32)
        t, ref = hp(t), hp(ref); c = ncc_map(t - t.mean(), ref); k = np.unravel_index(np.argmax(c), c.shape)
        dx, dy = k[1] * 2 - M, k[0] * 2 - M     # metal position of the patch minus where the stitch says it is
        rows.append((mx, my, dx, dy, float(c[k]))); print(f'({mx:.0f},{my:.0f}) metal-stitch ({dx:+d},{dy:+d}) ncc {c[k]:.2f}', flush=True)
A = np.array([r for r in rows if r[4] > 0.15])
if len(A) >= 3:
    print('dy vs y slope (scale error): %.5f   dx vs y slope: %.5f' % (np.polyfit(A[:, 1], A[:, 3], 1)[0], np.polyfit(A[:, 1], A[:, 2], 1)[0]))
