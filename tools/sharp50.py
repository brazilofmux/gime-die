# Per-frame sharpness of 50x quarter frames, for stitch50's SHARP= weighting.
# usage: sharp50.py pos.json out.json   (frames listed in pos.json). Value = median |Laplacian| relative to the median frame.
import sys, json, numpy as np, os
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from scipy import ndimage as nd
pos = json.load(open(sys.argv[1])); s = {}
for k in pos:
    a, i = k.split(',')
    g = np.asarray(Image.open(f'{G}/tiles86/q/a{a}/f{int(i):03d}.jpg').convert('L'), np.float32)[::2, ::2]
    s[k] = float(np.median(np.abs(nd.laplace(nd.gaussian_filter(g, 1)))))
m = np.median(list(s.values())); json.dump({k: v / m for k, v in s.items()}, open(sys.argv[2], 'w'))
print('frames', len(s), 'below 0.5:', sorted(k for k, v in s.items() if v / m < 0.5))
