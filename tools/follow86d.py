# Follow nets in a trace86d npz from seed points; list segments, vias and bends, and render each net.
# usage: follow86d.py nets.npz out.png x,y [x,y ...]     (seed points in the npz's half-stitch px)
import sys, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
from scipy import ndimage as nd
z = np.load(sys.argv[1]); Hl, Vl, nH, root = z['Hl'], z['Vl'], int(z['nH']), z['root']
mx0, my0 = z['origin']; PH = float(z['scale'])
Hs = nd.find_objects(Hl); Vs = nd.find_objects(Vl)
M = lambda x, y: (round(mx0 + x / PH), round(my0 + y / PH))
cols = [(255, 80, 80), (80, 255, 80), (90, 160, 255), (255, 220, 60), (255, 80, 255), (80, 255, 255)]
mask = np.zeros(Hl.shape + (3,), np.uint8); nets = []
for n, s in enumerate(sys.argv[3:]):
    x, y = map(int, s.split(','))
    ids = [nH + int(v) for v in np.unique(Vl[y - 4:y + 5, x - 6:x + 7]) if v] + [int(h) for h in np.unique(Hl[y - 6:y + 7, x - 4:x + 5]) if h]
    if not ids: print(s, 'no wire at seed'); continue
    r = root[ids[0]]; mem = [k for k in np.nonzero(root == r)[0] if k]
    ys = []
    print(f'net {n} from seed {s} (metal {M(x, y)}): {len(mem)} segments')
    for k in mem:
        if k <= nH:
            sl = Hs[k - 1]; mask[Hl == k] = cols[n % 6]
            print('   H y=%d x=%d..%d' % (M(0, (sl[0].start + sl[0].stop) // 2)[1], M(sl[1].start, 0)[0], M(sl[1].stop, 0)[0]))
        else:
            sl = Vs[k - nH - 1]; mask[Vl == k - nH] = cols[n % 6]
            print('   V x=%d y=%d..%d' % (M((sl[1].start + sl[1].stop) // 2, 0)[0], M(0, sl[0].start)[1], M(0, sl[0].stop)[1]))
        ys += [sl[0].start, sl[0].stop]
    nets.append((min(ys), max(ys)))
mask = nd.maximum_filter(mask, size=(1, 5, 1)) if mask.any() else mask
Image.fromarray(mask).save(sys.argv[2])
