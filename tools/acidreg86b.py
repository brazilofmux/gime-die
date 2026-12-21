# Register acid1 (rot 180) to a 50x stitch on blob (contact/via dot) maps, which ignore long wires.
# usage: acidreg86b.py stitch.png sx0 sy0 mx my [half=300] [search=100] [out.png]
# Prints the local correction: metal = rot180(acid) + (dx, dy), with the peak NCC and its margin over the runner-up.
import sys, numpy as np, os
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cellsim import ncc_map
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = 2.52; WM, HM = 28708, 24298
src = sys.argv[1]; sx0, sy0, mx, my = map(float, sys.argv[2:6])
hw = int(sys.argv[6]) if len(sys.argv) > 6 else 300; S = int(sys.argv[7]) if len(sys.argv) > 7 else 100
out = sys.argv[8] if len(sys.argv) > 8 else None
def blobs(x, s):
    x = nd.gaussian_filter(x, s); xx = nd.sobel(nd.sobel(x, 1), 1); yy = nd.sobel(nd.sobel(x, 0), 0); xy = nd.sobel(nd.sobel(x, 0), 1)
    d = xx * yy - xy * xy; d[(xx + yy) > 0] = 0      # bright and dark blobs give d>0; keep dark-centred? keep both signs of trace
    return np.sqrt(np.maximum(d, 0))
def blobs2(x, s):
    x = nd.gaussian_filter(x, s); xx = nd.sobel(nd.sobel(x, 1), 1); yy = nd.sobel(nd.sobel(x, 0), 0); xy = nd.sobel(nd.sobel(x, 0), 1)
    return np.sqrt(np.maximum(xx * yy - xy * xy, 0))
mx0, my0, mx1, my1 = mx - hw, my - hw, mx + hw, my + hw
st = np.asarray(Image.open(src).crop((int((mx0 - sx0) * P), int((my0 - sy0) * P), int((mx1 - sx0) * P), int((my1 - sy0) * P))).convert('L'), np.float32)
st1 = nd.zoom(st, 1 / P, order=1)
A = np.asarray(Image.open(G + '/1986 GIME/gime86acid1.tif').crop((int(WM - mx1) - S, int(HM - my1) - S, int(WM - mx0) + S, int(HM - my0) + S)).convert('L'), np.float32)[::-1, ::-1]
best = []
for s in (2.0, 3.0):
    T = blobs2(st1, s); R = blobs2(A, s)
    c = ncc_map(T - T.mean(), R); k = np.unravel_index(np.argmax(c), c.shape); v = c[k]
    c2 = c.copy(); c2[max(k[0] - 6, 0):k[0] + 7, max(k[1] - 6, 0):k[1] + 7] = -1
    best.append((float(v), float(v - c2.max()), s, k[1] - S, k[0] - S))
for v, m, s, dx, dy in best: print(f'sigma {s}: ncc {v:.3f} margin {m:.3f}  metal = rot180(acid) + ({-dx}, {-dy})')
if out:
    v, m, s, dx, dy = max(best)
    h, w = st1.shape; Ac = A[S + dy:S + dy + h, S + dx:S + dx + w]
    Ab = np.asarray(Image.fromarray(Ac.clip(0, 255).astype(np.uint8)).resize((st.shape[1], st.shape[0]), Image.BICUBIC), np.float32)
    def n(x): x = x - np.percentile(x, 1); return np.clip(x / max(np.percentile(x, 99), 1) * 255, 0, 255)
    rgb = np.stack([n(st), n(Ab), n(st) * 0.3 + n(Ab) * 0.7], -1).astype(np.uint8)
    Image.fromarray(np.concatenate([np.stack([n(st)] * 3, -1).astype(np.uint8), np.stack([n(Ab)] * 3, -1).astype(np.uint8), rgb], 1)).save(out)
