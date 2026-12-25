# Stitch a 1986 analog pad from the raw 50x quarter frames (the cell stitches in tiles86 stop short of the pads).
# usage: padstitch86.py R|G|B|V out.npy    -> array at 2.52 px per metal px, origin printed
import sys, os, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = 2.52
CY = {'R': 12876, 'G': 14370, 'B': 15870, 'V': 17370}
A = []
for n in ('eastA', 'eastB'):
    for key, (x, y) in json.load(open(f'{G}/tiles86/{n}_posa.json')).items():
        a, i = map(int, key.split(',')); A.append((i % 57, (a - 1) * 5 + i // 57, x, y))
A = np.array(A); A = A[A[:, 0] < 12]
M = np.c_[A[:, 0], A[:, 1], np.ones(len(A))]; cx, _, _, _ = np.linalg.lstsq(M, A[:, 2], rcond=None); cy, _, _, _ = np.linalg.lstsq(M, A[:, 3], rcond=None)
def load(c, r):
    q = np.asarray(Image.open(f'{G}/tiles86/q/a{r // 5 + 1}/f{(r % 5) * 57 + c:03d}.jpg').convert('L'), np.float32)
    s = nd.gaussian_filter(q[::8, ::8], 25); return q / nd.zoom(s, 8, order=1)[:1040, :1560]
SX, SY = 47, -225                              # the frame places carried on past the cells miss the metal image by this much here (pad edge, by eye, +-15)
x0, x1 = 25550 + SX, 27350 + SX; y0, y1 = CY[sys.argv[1]] - 850 + SY, CY[sys.argv[1]] + 850 + SY
H, W = int((y1 - y0) * K), int((x1 - x0) * K); S = np.zeros((H, W), np.float32); Wt = np.zeros((H, W), np.float32)
fr = []
for r in range(75):
    for c in range(8):
        fx, fy = cx @ (c, r, 1), cy @ (c, r, 1)
        if fx + 619 > x0 and fx < x1 and fy + 413 > y0 and fy < y1: fr.append((abs(fx - 26400) + abs(fy - (y0 + y1) / 2), c, r, fx, fy))
fr.sort(); ramp = np.minimum.outer(np.minimum(np.arange(1040), np.arange(1040)[::-1]), np.full(1560, 1e9)); ramp = np.minimum(ramp, np.minimum(np.arange(1560), np.arange(1560)[::-1])[None]) + 1.0
off = {}
for _, c, r, fx, fy in fr:
    q = load(c, r); X, Y = int(round((fx - x0) * K)), int(round((fy - y0) * K))
    near = [off[k] for k in ((c - 1, r), (c + 1, r), (c, r - 1), (c, r + 1)) if k in off]
    if near: dx, dy = np.round(np.mean(near, 0)).astype(int); X += dx; Y += dy
    else: dx = dy = 0
    a0, a1, b0, b1 = max(Y, 0), min(Y + 1040, H), max(X, 0), min(X + 1560, W)
    if a1 - a0 < 40 or b1 - b0 < 40: continue
    ref = np.where(Wt > 0, S / np.maximum(Wt, 1e-6), np.nan)[a0:a1, b0:b1]; sc = 0; ex = ey = 0
    ok = np.isfinite(ref)
    if ok.sum() > 60000:
        ys, xs = np.where(ok); s = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
        R = np.where(ok, ref - ref[ok].mean(), 0)[s]; Q = q[a0 - Y:a1 - Y, b0 - X:b1 - X][s]; Q = np.where(ok[s], Q - Q[ok[s]].mean(), 0)
        hp = lambda z: z - nd.gaussian_filter(z, 12)
        R, Q = hp(R), hp(Q); F = np.fft.irfft2(np.fft.rfft2(R) * np.conj(np.fft.rfft2(Q)), R.shape); h, w = F.shape; F = np.roll(F, (50, 50), (0, 1))[:101, :101]
        ey, ex = np.unravel_index(F.argmax(), F.shape); sc = F.max() / np.sqrt((R**2).sum() * (Q**2).sum()); ey -= 50; ex -= 50
        if sc < .25: ex = ey = 0
        X += ex; Y += ey
    off[c, r] = (int(dx + ex), int(dy + ey)); print(c, r, off[c, r], round(float(sc), 2))
    a0, a1, b0, b1 = max(Y, 0), min(Y + 1040, H), max(X, 0), min(X + 1560, W); w = ramp[a0 - Y:a1 - Y, b0 - X:b1 - X] ** 3
    S[a0:a1, b0:b1] += q[a0 - Y:a1 - Y, b0 - X:b1 - X] * w; Wt[a0:a1, b0:b1] += w
np.save(sys.argv[2], S / np.maximum(Wt, 1e-6)); print('origin', x0 - SX, y0 - SY, 'shape', H, W)
