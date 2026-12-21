# Pin map of a cell type: average its acid1 instances (aligned, any of 4 flips) and the 50x top-metal view of
# the same instances (same flip and shift). Routing over the cells differs from instance to instance and washes
# out; the cell's own metal is identical and stays.
# usage: pinmap86.py type out.png [max_instances]
# Output: acid average | metal average | blend (acid colour, metal as yellow), in the reference instance's acid
# orientation; also out.png.json with per-instance metal boxes and flips.
import os, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cellsim import ncc_map
from scipy import ndimage as nd
from PIL import Image, ImageDraw; Image.MAX_IMAGE_PIXELS = None
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = G + '/cells86'; WM, HM = 28708, 24298; P = 2.52
t = int(sys.argv[1]); out = sys.argv[2]; NMAX = int(sys.argv[3]) if len(sys.argv) > 3 else 80
d = json.load(open(f'{OUT}/types_cells2.json')); cl = np.array(d['cl'])
Pc = json.load(open(f'{OUT}/cells2.json')); cols = json.load(open(G + '/tools/cols86_acid1.json'))
fit = json.load(open(G + '/tools/acid86_to_metal.json')); FX, FY = np.array(fit['dx']), np.array(fit['dy'])
colimg = {ci: np.load(f'{OUT}/col{ci:02d}.npy', mmap_mode='r') for ci in range(20)}
# stitches: (file, metal origin x, y, metal extent)
ST = [('tiles86/eastA.png', 19404, 9503, 19400, 9500, 25400, 16000),
      ('tiles86/eastB.png', 19403, 16004, 19400, 16000, 25400, 22500),
      ('tiles86/strip22e.png', 21508, 7202, 21500, 7200, 23400, 22000),
      ('tiles86/west22.png', 19416, 13002, 19400, 13000, 22600, 19000),
      ('tiles86/romsram86c.png', 16307, 3024, 16300, 3000, 25400, 10000),
      ('tiles86/westW.png', 15402, 13002, 15400, 13000, 19700, 22000),
      ('tiles86/south22.png', 19416, 18503, 19400, 18500, 22600, 22000)]
stimg = {}
M, HALF = 10, 200
def grab(i):
    ci, a, b = Pc[i]; return np.asarray(colimg[ci][max(a - 2300 - M, 0):b - 2300 + M, 270 - HALF:270 + HALF]).astype(np.float32)
def hp(x): g = x.mean(2) if x.ndim == 3 else x; return g - nd.gaussian_filter(g, 10)
def metal_crop(i):
    """top-metal view of the acid box of instance i, in acid orientation at acid scale (None if not stitched)"""
    ci, a, b = Pc[i]; cx = cols[ci][0]
    ax0, ax1, ay0, ay1 = cx - HALF, cx + HALF, max(a - M, 2300), b + M
    # acid box -> metal box (rot180 + local correction)
    mxc, myc = WM - 1 - cx, HM - 1 - (a + b) / 2
    dx, dy = FX @ [mxc, myc, 1], FY @ [mxc, myc, 1]
    mx0, mx1 = WM - ax1 + dx, WM - ax0 + dx; my0, my1 = HM - ay1 + dy, HM - ay0 + dy
    for f, ox, oy, X0, Y0, X1, Y1 in ST:
        if X0 + 5 <= mx0 and mx1 <= X1 - 5 and Y0 + 5 <= my0 and my1 <= Y1 - 5:
            if f not in stimg: stimg[f] = Image.open(G + '/' + f)
            im = stimg[f].crop((int(round((mx0 - ox) * P)), int(round((my0 - oy) * P)), int(round((mx1 - ox) * P)), int(round((my1 - oy) * P))))
            im = im.convert('L').resize((int(round(mx1 - mx0)), int(round(my1 - my0))), Image.BILINEAR).rotate(180)
            return np.asarray(im, np.float32), (round(mx0), round(my0), round(mx1), round(my1))
    return None, None
idx = np.nonzero(cl == t)[0]; H = np.array([Pc[i][2] - Pc[i][1] for i in idx])
ref_i = idx[np.argsort(H)[len(H) // 2]]; ref = grab(ref_i); R = hp(ref)
Ri = R[M:-M, 10:-10]
accA = np.zeros(ref.shape, np.float32); accM = np.zeros(ref.shape[:2], np.float32); nA = nM = 0; meta = []; mlist = []
for i in idx[:NMAX * 3]:
    if nM >= NMAX: break
    s = grab(i); best = None
    for f in range(4):
        S = s[::-1] if f in (1, 3) else s; S = S[:, ::-1] if f in (2, 3) else S
        if S.shape[0] < Ri.shape[0] or S.shape[1] < Ri.shape[1]: continue
        mp = ncc_map(Ri, hp(S)); k = np.unravel_index(np.argmax(mp), mp.shape)
        if best is None or mp[k] > best[0]: best = (mp[k], f, k)
    if best is None or best[0] < 0.55: continue
    v, f, (ky, kx) = best; sy, sx = ky - M, kx - 10
    S = s[::-1] if f in (1, 3) else s; S = S[:, ::-1] if f in (2, 3) else S
    Sh = nd.shift(S, (-sy, -sx, 0), order=1, mode='nearest'); h = min(Sh.shape[0], accA.shape[0])
    accA[:h] += Sh[:h]; nA += 1
    m, box = metal_crop(i)
    if m is None: continue
    if m.shape[0] != s.shape[0] or m.shape[1] != s.shape[1]:
        m = np.asarray(Image.fromarray(m).resize((s.shape[1], s.shape[0]), Image.BILINEAR), np.float32)
    m = m[::-1] if f in (1, 3) else m; m = m[:, ::-1] if f in (2, 3) else m
    mh = nd.shift(m, (-sy, -sx), order=1, mode='nearest'); h = min(mh.shape[0], accM.shape[0])
    mh = (mh - mh.mean()) / (mh.std() + 1e-6)
    mm_ = np.zeros(accM.shape, np.float32); mm_[:h] = mh[:h]; mlist.append(mm_)
    accM[:h] += mh[:h]; nM += 1; meta.append({'i': int(i), 'flip': int(f), 'metal_box': box, 'ncc': round(float(v), 3)})
# second pass: registration of each metal crop is only good to ~10 px; align each to the first average (+-12 px)
if nM >= 3:
    for it in range(2):
        ref_m = accM / nM; Rm = ref_m[14:-14, 14:-14]; Rm = Rm - Rm.mean(); new = np.zeros_like(accM)
        for n_, mm_ in enumerate(mlist):
            c = ncc_map(Rm, mm_); k = np.unravel_index(np.argmax(c), c.shape)
            sh = nd.shift(mm_, (14 - k[0], 14 - k[1]), order=1, mode='nearest'); new += sh; meta[n_]['metal_shift'] = [int(14 - k[1]), int(14 - k[0])]
        accM = new
    print('metal re-alignment shifts (x,y):', [m['metal_shift'] for m in meta])
print(f'type {t}: {len(idx)} instances, {nA} aligned in acid1, {nM} with 50x metal', flush=True)
A = (accA / max(nA, 1)).clip(0, 255).astype(np.uint8)
Mv = accM / max(nM, 1); Mn = ((Mv - Mv.min()) / (np.ptp(Mv) + 1e-6) * 255).astype(np.uint8)
blend = A.astype(np.float32) * 0.6; mm = Mn.astype(np.float32) / 255
blend[..., 0] += mm * 110; blend[..., 1] += mm * 110
Z = 3
row = [Image.fromarray(A), Image.fromarray(np.stack([Mn] * 3, -1)), Image.fromarray(blend.clip(0, 255).astype(np.uint8))]
W = sum(r.width for r in row) + 8; o = Image.new('RGB', (W, A.shape[0])); x = 0
for r in row: o.paste(r, (x, 0)); x += r.width + 4
o = o.resize((o.width * Z, o.height * Z), Image.NEAREST); dr = ImageDraw.Draw(o)
for k in range(0, A.shape[0], 10):
    dr.line((0, k * Z, 8 if k % 50 else 20, k * Z), fill=(255, 255, 0))
dr.text((4, 4), f'type {t}  acid n={nA}  metal n={nM}', fill=(255, 255, 0))
o.save(out); np.save(out + '.metal.npy', Mv); np.save(out + '.acid.npy', A)
json.dump({'type': t, 'ref': int(ref_i), 'instances': meta}, open(out + '.json', 'w'))
