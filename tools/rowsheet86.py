# Contact sheet of one wire row across every copy of a cell, to judge by eye whether a wire passes through.
# family86.py's automatic both/one/none count is fooled by wide vertical strips and by lookalike cells; this shows why.
# usage: rowsheet86.py ffind_output span row_offset out.png min_score     (row_offset = metal y of the row minus y0 of the searched stretch)
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look86 as L, viapins86 as V; from scipy import ndimage as nd; from PIL import Image, ImageDraw
G = V.G; ix = L.ix; K = 2.52; HW = 210; S = 2; P = 60; R = 24; RX = 6
def metal(ci, y0, y1):
    yc = (y0 + y1) / 2; best = None
    for k, (a, b) in ix['xc'].items():
        n, c = k.split(':'); e = V.EXT[V.ST.index(n)]
        if int(c) != ci: continue
        cm = V.base(ci, yc) + a + b * (yc - 12000); m = min(cm - HW - e[0], e[2] - cm - HW, y0 - e[1], e[3] - y1)
        if best is None or m > best[0]: best = (m, n, e, cm)
    if best is None or best[0] < -25: return None
    _, n, e, cm = best; im = Image.open(f'{G}/tiles86/{n}.png').convert('L')
    return np.asarray(im.crop([int(q * K) for q in (cm - HW - e[0], y0 - e[1], cm + HW - e[0], y1 - e[1])]).resize((2 * HW * S, int((y1 - y0) * S)), Image.LANCZOS), np.float32)
hp = lambda z: nd.gaussian_filter(z, 2) - nd.gaussian_filter(z, 20)
if __name__ == '__main__':
    f, span, off, out, thr = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4], float(sys.argv[5]); C = []
    for l in open(f):
        q = l.split()
        if len(q) == 5 and q[0][0] in '01' and float(q[0]) >= thr:
            c, y, fl = int(q[1]), int(q[2]), int(q[4]); s = 20 if fl else 0; m = metal(c, y - P - s, y + span + P - s)
            if m is not None: C.append((c, y, fl, m[::-1] if fl else m))
    c0 = int(P * S); ref = hp(C[0][3]); B = []
    for c, y, fl, m in C:
        h = hp(m)[:, 60:-60]; t = np.zeros_like(h); t[c0:-c0] = ref[c0:-c0, 60:-60]
        k = np.fft.irfft2(np.fft.rfft2(h) * np.conj(np.fft.rfft2(t)), s=h.shape); _, d, x = max((float(k[d, x]), d, x) for d in range(-R, R + 1) for x in range(-RX, RX + 1))
        a = np.roll(h, (-d, -x), (0, 1))[c0:-c0].ravel(); r = np.corrcoef(a, ref[c0:-c0, 60:-60].ravel())[0, 1]; B.append((c, y, fl, r, nd.shift(m, (-d, -x), order=1, mode='nearest')))
    n = -(-len(B) // 2); w, h = 2 * HW * S, 75 * S; im = Image.new('RGB', (2 * w + 20, n * (h + 16)), (40, 0, 0)); D = ImageDraw.Draw(im)
    for i, (c, y, fl, r, z) in enumerate(B):
        q = z[int((P + off - 38) * S):][:h]; q = np.clip((q - np.percentile(q, 1)) / (np.percentile(q, 99) - np.percentile(q, 1)) * 255, 0, 255).astype(np.uint8)
        X, Y = i // n * (w + 20), i % n * (h + 16); im.paste(Image.fromarray(q), (X, Y + 14)); D.text((X + 2, Y), f'col {c} y {y} flip {fl} metal match {r:.2f}', fill=(255, 255, 0))
    im.save(out); print(len(B), 'copies', im.size)
