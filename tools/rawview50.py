# Look at a metal point in every raw 50x quarter frame that covers it, sharpest first.
# usage: rawview50.py stitchname mx,my out.png [R=70 metal px]
# Uses tiles86/<stitch>_posa.json (+ .scale.json) for frame placement. Local sharpness = variance of a
# Laplacian of the window. Tiles: the stitch crop first (labelled 'stitch'), then frames, each with a cross at the point.
import sys, os, glob, json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = 2.52; QW, QH = 1560, 1040
name = sys.argv[1]; mx, my = map(float, sys.argv[2].split(',')); out = sys.argv[3]
R = float(sys.argv[4]) if len(sys.argv) > 4 else 70
POS = json.load(open(f'{G}/tiles86/{name}_posa.json'))
FS = json.load(open(f'{G}/tiles86/{name}_posa.json.scale.json'))['scale']
k = P / FS                                    # raw quarter px per metal px
tiles = []
for key, (fx, fy) in POS.items():
    u = (mx - fx) * k; v = (my - fy) * k
    r = R * k
    if not (0 <= u < QW and 0 <= v < QH): continue
    a, i = key.split(','); f = f'{G}/tiles86/q/a{a}/f{int(i):03d}.jpg'
    if not os.path.exists(f): continue
    q = np.asarray(Image.open(f).convert('L'), np.float32)
    qp = np.pad(q, int(r) + 2, mode='constant', constant_values=np.nan)
    w = qp[int(v):int(v + 2 * r), int(u):int(u + 2 * r)]
    ok = np.isfinite(w); core = w[int(r * 0.6):int(r * 1.4), int(r * 0.6):int(r * 1.4)]
    if not np.isfinite(core).all(): continue          # the point's own neighbourhood must be in the frame
    s = float(nd.laplace(nd.gaussian_filter(core, 1.0)).var() / (core.var() + 1e-6) * 1e3)
    w = np.where(ok, w, np.nanmedian(w))
    tiles.append((s, key, w, min(u, QW - u, v, QH - v) / k))
tiles.sort(key=lambda t: -t[0])
# stitch crop for reference
st = None
meta = json.load(open(f'{G}/tiles86/{name}.png.json')) if os.path.exists(f'{G}/tiles86/{name}.png.json') else None
S = 3                                          # display px per metal px
cells = []
for s, key, w, edge in tiles[:8]:
    im = Image.fromarray(np.clip((w - np.percentile(w, 1)) / (np.percentile(w, 99) - np.percentile(w, 1) + 1e-6) * 255, 0, 255).astype(np.uint8))
    im = im.resize((int(2 * R * S), int(2 * R * S)), Image.LANCZOS).convert('RGB'); d = ImageDraw.Draw(im)
    c = R * S; d.line((c - 10, c, c + 10, c), fill=(255, 0, 0)); d.line((c, c - 10, c, c + 10), fill=(255, 0, 0))
    d.text((4, 4), f'{key} sharp {s:.1f} edge {edge:.0f}', fill=(255, 255, 0))
    for t in range(-int(R) // 20 * 20, int(R) + 1, 20):
        d.text((c + t * S - 6, im.height - 12), f'{t:+d}', fill=(0, 255, 255))
    cells.append(im)
    print(f'{key}: sharpness {s:.1f}, {edge:.0f} metal px from the frame edge')
if not cells: print('no frame covers this point'); sys.exit()
n = len(cells); cw = cells[0].width; o = Image.new('RGB', (min(n, 4) * (cw + 6), ((n + 3) // 4) * (cw + 6)))
for j, im in enumerate(cells): o.paste(im, ((j % 4) * (cw + 6), (j // 4) * (cw + 6)))
o.save(out)
