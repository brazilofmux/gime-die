# Repairs the two bands that mosaic50 drew sideways (found with stitchmap86.py). usage: fixstitch86.py w1s|w2s
# Keeps the first picture as tiles86/NAME_unfixed.png and always starts from it. Afterwards run trace86d.py on the stitch and viascan86.py.
import os, sys, shutil, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = 2.52
# y0, y1 of the band; then pieces: true x0, x1, shift (true = drawn + shift; None = no 50x picture there, taken from the 1x whole-chip photo)
FIX = {'w1s': ((11275, 12404), [(13703, 14003, [(13258, 13271, None), (13271, 13700, 12), (13700, 14686, -44), (14686, 14733, None)])]),
       'w2s': ((7100, 12400), [(14316, 14436, [(9726, 10640, -64), (10640, 11342, -58), (11342, 11400, None)]),
                               (14436, 14648, [(9784, 10640, -64), (10640, 11342, -58), (11342, 11400, None)])])}
n = sys.argv[1]; (ox, oy), bands = FIX[n]; p, q = f'{G}/tiles86/{n}.png', f'{G}/tiles86/{n}_unfixed.png'
if not os.path.exists(q): shutil.copy2(p, q)
im = Image.open(q); src = np.asarray(im); out = src.copy(); g2 = np.load(f'{G}/tiles86/g2.npy', mmap_mode='r')
X = lambda x: int(round((x - ox) * K)); Y = lambda y: int(round((y - oy) * K))
for y0, y1, parts in bands:
    a, b = Y(y0), Y(y1)
    for x0, x1, s in parts:
        c, d = X(x0), min(X(x1), src.shape[1])
        if s is not None: e = int(round(s * K)); out[a:b, c:d] = src[a:b, c - e:d - e]
        else:
            t = np.asarray(g2[y0 // 2:y1 // 2 + 1, x0 // 2:x1 // 2 + 1], np.float32); r = src[a:b, max(0, c - 800):c].astype(np.float32)
            t = np.clip((t - t.mean()) / t.std() * r.std() + r.mean(), 0, 255).astype(np.uint8)
            t = np.asarray(Image.fromarray(t).resize((d - c, b - a), Image.BICUBIC)); out[a:b, c:d] = t if out.ndim == 2 else t[..., None]
Image.fromarray(out).save(p); print(n, 'repaired', out.shape)
