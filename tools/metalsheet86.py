# Contact sheet of every averaged cell: metal (left) and transistor level (right) in the same frame. Output: maps/metal_cells86.jpg
import os, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import acidcells86 as A
from scipy import ndimage as nd
from PIL import Image, ImageDraw
b = json.load(open(f'{A.G}/cells86/metal/index.json'))['types']; W = 970; DX = 22; DY = 1      # acid -> metal shift, 1.26 px per metal px
n8 = lambda a: np.clip((a - np.percentile(a, 1)) / (np.percentile(a, 99) - np.percentile(a, 1)) * 255, 0, 255).astype(np.uint8)
T = []
for t in b:
    a, n, c = A.acid(t); T.append((f"t{t}  copies {b[t]['used']}/{b[t]['copies']}  split-half {b[t]['split_half']}", np.hstack([n8(A.metal(t)), n8(nd.shift(a, (DY, DX), order=1, mode='nearest'))])))
T.sort(key=lambda q: q[1].shape[0]); y = [0] * 4; P = []
for s, im in T: k = int(np.argmin(y)); P.append((k * W, y[k], s, im)); y[k] += im.shape[0] + 24
o = Image.new('L', (4 * W, max(y))); d = ImageDraw.Draw(o)
for x, yy, s, im in P: d.text((x + 4, yy + 3), s, fill=255); o.paste(Image.fromarray(im), (x, yy + 16))
o.resize((o.width * 3 // 4, o.height * 3 // 4), Image.LANCZOS).save(f'{A.G}/maps/metal_cells86.jpg', quality=85); print(o.size, len(T), 'types')
