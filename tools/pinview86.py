# Render a pin map: acid1 average with the averaged 50x metal outlined (bright metal = filled outline).
# usage: pinview86.py cells86/pinmaps/tNNN.png out.png [zoom=4] [pct=65]
import sys, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
base = sys.argv[1]; out = sys.argv[2]; Z = int(sys.argv[3]) if len(sys.argv) > 3 else 4; pct = float(sys.argv[4]) if len(sys.argv) > 4 else 65
A = np.load(base + '.acid.npy'); M = np.load(base + '.metal.npy')
Ms = nd.gaussian_filter(M, 1.5); m = Ms > np.percentile(Ms, pct)
m = nd.binary_opening(m, np.ones((3, 3)))
edge = m & ~nd.binary_erosion(m, np.ones((3, 3)))
a = Image.fromarray(A).resize((A.shape[1] * Z, A.shape[0] * Z), Image.BICUBIC)
e = np.asarray(Image.fromarray((edge * 255).astype(np.uint8)).resize(a.size, Image.NEAREST)) > 0
f = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize(a.size, Image.NEAREST)) > 0
o = np.asarray(a, np.float32).copy(); o[f] = o[f] * 0.75 + np.array([255, 230, 0]) * 0.25; o[e] = (255, 230, 0)
im = Image.fromarray(o.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
for k in range(0, A.shape[0], 10): d.line((0, k * Z, 10 if k % 50 else 24, k * Z), fill=(0, 255, 255)); d.text((26, k * Z - 6), str(k), fill=(0, 255, 255)) if k % 50 == 0 else None
for k in range(0, A.shape[1], 50): d.line((k * Z, 0, k * Z, 14), fill=(0, 255, 255)); d.text((k * Z + 2, 14), str(k), fill=(0, 255, 255))
im.save(out)
