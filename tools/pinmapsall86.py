# Edge-pin maps for all common cell types, from metal alone (see edgepins86.py for the idea).
# For each type with >= MINC copies in the stitched area: count copies with an inward track end per 17-px bin per
# side; a pin is a bin whose count exceeds the 99th percentile of the max-bin count of NREP random window sets of
# the same size and height in the same columns. Adjacent significant bins merge (pin = count-weighted centre).
# Output: cells86/edgepins.json {type: {"n": copies, "height": h, "pins": [{"side","y","count"}]}}
import numpy as np, json, sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import followx86 as F
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 28708, 24298
cols = json.load(open(G + '/tools/cols86_acid1.json')); fit = json.load(open(G + '/tools/acid86_to_metal.json'))
cells = json.load(open(G + '/cells86/cells2.json')); tc = json.load(open(G + '/cells86/types_cells2.json'))
LOCAL = {3: (16, -13), 4: (-22, -13)}
MINC = int(os.environ.get('MINC', 6)); NREP = int(os.environ.get('NREP', 150)); B = 17
def colc(ci, my):
    cm = W - 1 - cols[ci][0]; return cm + fit['dx'][0] * cm + fit['dx'][1] * my + fit['dx'][2] + LOCAL.get(ci, (0, 0))[0]
ends = []
CAPONLY = bool(os.environ.get('CAPONLY'))
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
for n, s in F.S.items():
    img = np.asarray(Image.open(f'{G}/tiles86/{n}.png').reduce(2), np.float32) if CAPONLY else None
    if CAPONLY: dk, bt = np.percentile(img[::7, ::7], [20, 80]); thr = dk + 0.3 * (bt - dk)
    for sl in s['Hs']:
        if sl is None: continue
        yc = (sl[0].start + sl[0].stop) // 2; y = s['oy'] + yc / s['PH']
        for xe, d, k in ((sl[1].start, -1, 0), (sl[1].stop - 1, 1, 1)):
            if CAPONLY:
                # a plain cap: dark field 6..16 metal px past the end, across +-4 px of the track
                a, b = sorted((xe + d * 8, xe + d * 20))
                w = img[max(yc - 5, 0):yc + 6, max(a, 0):max(b, 1)]
                if w.size == 0 or (w < thr).mean() < 0.8: continue
            ends.append((s['ox'] + xe / s['PH'] + (0 if k == 0 else 1 / s['PH']), y, k))
E = np.array(ends)
order = np.argsort(E[:, 1]); E = E[order]
def inward(cm, my0, my1, vflip, hflip):
    a, b = np.searchsorted(E[:, 1], [my0, my1]); e = E[a:b]; dx = e[:, 0] - cm
    m = (np.abs(dx) >= 140) & (np.abs(dx) <= 186) & (((dx < 0) & (e[:, 2] == 0)) | ((dx > 0) & (e[:, 2] == 1)))
    e, dx = e[m], dx[m]
    yo = (e[:, 1] - my0) if not vflip else (my1 - e[:, 1])
    side = np.where(dx < 0, 0, 1); side = side if not hflip else 1 - side
    return side, yo
def inst_geom(i):
    ci, a, b = cells[i]; ly = LOCAL.get(ci, (0, 0))[1]
    my0 = H - 1 - b + ly + fit['dy'][2]; my1 = H - 1 - a + ly + fit['dy'][2]; cm = colc(ci, (my0 + my1) / 2)
    return ci, my0, my1, cm
def inside(cm, my0, my1):
    # the whole cell (+-200 x, its y span) lies inside some traced stitch, 50 px from its edges
    return any(s['ext'][0] + 50 < cm - 200 and cm + 200 < s['ext'][2] - 50 and s['ext'][1] + 50 < my0 and my1 < s['ext'][3] - 50 for s in F.S.values())
def counts(sets):
    c = collections.defaultdict(set)
    for k, (side, yo) in enumerate(sets):
        for s_, y_ in zip(side, yo): c[(int(s_), int(y_ // B))].add(k)
    return c
rng = np.random.default_rng(5)
starts = collections.defaultdict(list)          # real cell top edges per column (metal y), within the stitched band
for i in range(len(cells)):
    ci, my0, my1, cm = inst_geom(i)
    if inside(cm, my0, my0 + 300): starts[ci].append(my0)
bytype = collections.defaultdict(list)
for i in range(len(cells)):
    ci, my0, my1, cm = inst_geom(i)
    if inside(cm, my0, my1): bytype[tc['cl'][i]].append(i)
out = {}
for t, ids in sorted(bytype.items(), key=lambda kv: -len(kv[1])):
    if len(ids) < MINC: continue
    hgt = float(np.median([inst_geom(i)[2] - inst_geom(i)[1] for i in ids]))
    sets = []; ysets = []
    for i in ids:
        ci, my0, my1, cm = inst_geom(i); f = tc['flip'][i]
        sets.append(inward(cm, my0, my1, f in (1, 3), f in (2, 3)))
    c = counts(sets)
    colsel = [cells[i][0] for i in ids]; nullmax = []
    for _ in range(NREP):
        ss = []
        for ci in colsel:
            # grid-aligned null: start the window at a real cell boundary (any type) in the same column
            j = int(rng.choice(starts[ci])); my0 = j
            ss.append(inward(colc(ci, my0 + hgt / 2), my0, my0 + hgt, rng.random() < .5, False))
        cc = counts(ss); nullmax.append(max([len(v) for v in cc.values()] + [0]))
    thr = float(np.percentile(nullmax, 99))
    sig = sorted((k, len(v)) for k, v in c.items() if len(v) > thr)
    pins = []
    for (side, b), n in sig:
        if pins and pins[-1]['side'] == 'LR'[side] and b - pins[-1]['_b'] <= 1:
            p = pins[-1]; p['y'] = (p['y'] * p['count'] + (b + .5) * B * n) / (p['count'] + n); p['count'] = max(p['count'], n); p['_b'] = b
        else: pins.append(dict(side='LR'[side], y=(b + .5) * B, count=n, _b=b))
    for p in pins: p.pop('_b'); p['y'] = round(p['y'])
    out[str(t)] = dict(n=len(ids), height=round(hgt), null99=thr, pins=pins)
    print(f't{t}: {len(ids)} copies, h {hgt:.0f}, chance max (99%) {thr:.0f}: pins {[(p["side"], p["y"], p["count"]) for p in pins]}', flush=True)
json.dump(out, open(G + '/cells86/edgepins.json', 'w'), indent=1)
