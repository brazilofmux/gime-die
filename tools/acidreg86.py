# Register acid1 (rotated 180) to a 50x stitch around a metal point; report the local acid->metal offset and save
# a side-by-side (stitch | acid | blend).
# usage: acidreg86.py stitch.png sx0 sy0 mx my half out.png      (stitch origin and point in metal px)
# Prints: dx dy such that metal = (28707 - ax + dx, 24297 - ay + dy) locally.
import sys, numpy as np, os
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cellsim import ncc_map
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = 2.52; WM, HM = 28708, 24298
src = sys.argv[1]; sx0, sy0, mx, my, hw = map(float, sys.argv[2:7]); out = sys.argv[7]
mx0, my0, mx1, my1 = mx - hw, my - hw, mx + hw, my + hw
st = np.asarray(Image.open(src).crop((int((mx0 - sx0) * P), int((my0 - sy0) * P), int((mx1 - sx0) * P), int((my1 - sy0) * P))), np.float32)
st1 = nd.zoom(st, 1 / P, order=1)
pad = 80
# acid pixel ax maps to metal WM-1-ax: the metal box [mx0,mx1) is acid [WM-1-mx1+1, WM-1-mx0+1)
ax0, ay0 = int(WM - mx1) - pad, int(HM - my1) - pad; ax1, ay1 = int(WM - mx0) + pad, int(HM - my0) + pad
A = np.asarray(Image.open(G + '/1986 GIME/gime86acid1.tif').crop((ax0, ay0, ax1, ay1)).convert('L'), np.float32)[::-1, ::-1]
def edge(x): x = nd.gaussian_filter(x, 1.5); return np.hypot(nd.sobel(x, 0), nd.sobel(x, 1))
T = edge(st1)[10:-10, 10:-10]; c = ncc_map(T - T.mean(), edge(A)); k = np.unravel_index(np.argmax(c), c.shape)
dy, dx = k[0] - 10 - pad, k[1] - 10 - pad
# stitch metal point (mx0+u) shows the same feature as rotated-acid column (pad+dx+u): acid-predicted metal is off by -dx
print(f'ncc {c[k]:.3f}  metal = rot180(acid) + ({-dx}, {-dy})')
h, w = st1.shape; Ac = A[pad + dy:pad + dy + h, pad + dx:pad + dx + w]
Ab = np.asarray(Image.fromarray(Ac.clip(0, 255).astype(np.uint8)).resize((st.shape[1], st.shape[0]), Image.BICUBIC), np.float32)
def n(x): x = x - np.percentile(x, 1); return np.clip(x / np.percentile(x, 99) * 255, 0, 255)
rgb = np.stack([n(st), n(Ab), n(st) * 0.3 + n(Ab) * 0.7], -1).astype(np.uint8)
Image.fromarray(np.concatenate([np.stack([n(st)] * 3, -1).astype(np.uint8), np.stack([n(Ab)] * 3, -1).astype(np.uint8), rgb], 1)).save(out)
