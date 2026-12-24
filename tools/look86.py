# Metal and transistor level side by side at any spot in a cell column, in metal coordinates.
# usage: look86.py column y0 y1 out.png [stitch]
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import viapins86 as V
from scipy import ndimage as nd
from PIL import Image, ImageDraw; Image.MAX_IMAGE_PIXELS = None
G = V.G; ix = json.load(open(f'{G}/cells86/metal/index.json')); K = 2.52; HW = 210; H = 24298
def look(ci, y0, y1, S=3.2, stitch=None):
    yc = (y0 + y1) / 2; best = None
    for k, (a, b) in ix['xc'].items():
        n, c = k.split(':'); j = V.ST.index(n); e = V.EXT[j]
        if int(c) != ci or (stitch and n != stitch): continue
        cm = V.base(ci, yc) + a + b * (yc - 12000); m = min(cm - HW - e[0], e[2] - cm - HW, y0 - e[1], e[3] - y1)
        if best is None or m > best[0]: best = (m, n, e, cm)
    if best is None and ci == 16:                    # lies on the seam of w2 and w3: offsets are the mean of columns 15 and 17
        n = stitch or ('w3n' if yc < 12400 else 'w3s'); e = V.EXT[V.ST.index(n)]; best = (0, n, e, V.base(ci, yc) + (-2.2 if yc < 12400 else -8.4) - .0024 * (yc - 12000))
    _, n, e, cm = best; da, db = ix['dy'].get(f'{n}:{ci}', (-20., 0.) if ci != 16 else (-7.4, .0009) if yc < 12400 else (-19.3, .0009)); dy = da + db * (yc - 12000)
    im = Image.open(f'{G}/tiles86/{n}.png').convert('L'); w, h = int(2 * HW * S), int((y1 - y0) * S)
    m = np.asarray(im.crop([int(q * K) for q in (cm - HW - e[0], y0 - e[1], cm + HW - e[0], y1 - e[1])]).resize((w, h), Image.LANCZOS), np.float32)
    # metal (x, y) -> acid: y_acid_metal = y - dy ; acid row = H-1-(y_acid_metal - fit) ; x about the column centre, 22/1.26 px apart
    c = np.load(f'{G}/cells86/col{ci:02d}.npy', mmap_mode='r'); Y = np.arange(h) / S + y0 - dy; R = H - 1 - (Y - V.fit['dy'][2]) - 2300
    X = 270 - (np.arange(w) / S - HW - 22 / 1.26); r0 = max(int(R.min()) - 2, 0); q = np.asarray(c[r0:int(R.max()) + 3], np.float32); q = q.mean(2) if q.ndim == 3 else q
    a = nd.map_coordinates(q, np.meshgrid(R - r0, X, indexing='ij'), order=1, mode='nearest')
    n8 = lambda z: np.clip((z - np.percentile(z, .5)) / (np.percentile(z, 99.5) - np.percentile(z, .5)) * 255, 0, 255).astype(np.uint8)
    o = Image.new('RGB', (2 * w + 10, h)); d = ImageDraw.Draw(o)
    for k, z in enumerate((m, a)):
        o.paste(Image.fromarray(n8(z)), (k * (w + 10), 0))
        for x in range(int(cm - HW) // 50 * 50 + 50, int(cm + HW), 50): u = k * (w + 10) + (x - cm + HW) * S; d.line((u, 0, u, h), fill=(0, 90, 160)); d.text((u + 2, 1), str(x), fill=(255, 255, 0))
        for y in range(y0 // 50 * 50 + 50, y1, 50): u = (y - y0) * S; d.line((k * (w + 10), u, k * (w + 10) + w, u), fill=(0, 90, 160)); d.text((k * (w + 10) + 2, u + 1), str(y), fill=(255, 255, 0))
    return o, n, cm
if __name__ == '__main__':
    o, n, cm = look(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), stitch=sys.argv[5] if len(sys.argv) > 5 else None); o.save(sys.argv[4]); print(n, 'column centre %.0f' % cm, o.size)
