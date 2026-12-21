# Wire-tilt check: alignment angle of vertical and of horizontal wires in a stitch vs the metal image.
# usage: angle50.py stitch.png sx0 sy0  mx0 my0 mx1 my1      (stitch origin in metal px; box in metal px)
# Prints degrees: for verticals, the shear angle that best stacks columns (x drift per y);
# for horizontals, the same on the transposed image (y drift per x). Stitch minus metal is the error to fix.
import sys, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
from scipy import ndimage as nd
def best_angle(a):
    a = a - nd.uniform_filter(a, 31); H, W = a.shape; yy = np.arange(H) - H / 2; res = []
    for d in np.arange(-1.0, 1.001, 0.01):
        t = np.tan(np.radians(d)); acc = np.zeros(W + 400); sh = np.round(yy * t).astype(int) + 200
        for i in range(H): acc[sh[i]:sh[i] + W] += a[i]
        res.append((acc[200:-200].var(), d))
    return max(res)[1]
src = sys.argv[1]; sx0, sy0 = float(sys.argv[2]), float(sys.argv[3]); mx0, my0, mx1, my1 = map(int, sys.argv[4:8])
g2 = np.load(sys.argv[8] if len(sys.argv) > 8 else 'tiles86/g2.npy', mmap_mode='r')
m = np.asarray(g2[my0 // 2:my1 // 2, mx0 // 2:mx1 // 2], np.float32)
S = 2.52 / 4; B = Image.open(src); B = B.crop((int((mx0 - sx0) * 2.52), int((my0 - sy0) * 2.52), int((mx1 - sx0) * 2.52), int((my1 - sy0) * 2.52))).reduce(4)
s = np.asarray(B, np.float32)
mv, mh = best_angle(m), best_angle(m.T); sv, sh = best_angle(s), best_angle(s.T)
print(f'vertical wires: metal {mv:+.2f}  stitch {sv:+.2f}  error {sv - mv:+.2f} deg')
print(f'horizontal wires: metal {mh:+.2f}  stitch {sh:+.2f}  error {sh - mh:+.2f} deg')
