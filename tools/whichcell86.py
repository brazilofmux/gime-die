# Which cell instance lies at a metal point?  usage: whichcell86.py x,y [x,y ...]
# metal -> acid1: undo the per-column local correction, then the die-wide fit, then rot180.
# Prints column, the cell instance covering that row (cells2.json, types_cells2.json, library.json) and its neighbours.
import sys, os, json
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 28708, 24298
cols = json.load(open(f'{G}/tools/cols86_acid1.json'))
fit = json.load(open(f'{G}/tools/acid86_to_metal.json'))
cells = json.load(open(f'{G}/cells86/cells2.json')); tc = json.load(open(f'{G}/cells86/types_cells2.json'))
lib = {e['type']: e for e in json.load(open(f'{G}/cells86/library.json'))}
LOCAL = {3: (16, -13), 4: (-22, -13)}          # metal = fit + local (measured on vertical edges)
def name(t):
    e = lib.get(t); return f'type {t}' + (f' {e["name"]}' if e and e.get('name') else '')
for a in sys.argv[1:]:
    mx, my = map(float, a.split(','))
    best = None
    for ci, c in enumerate(cols):
        cm = W - 1 - c[0]; cm += fit['dx'][0] * cm + fit['dx'][1] * my + fit['dx'][2]
        if best is None or abs(mx - cm) < abs(mx - best[1]): best = (ci, cm)
    ci, cm = best
    lx, ly = LOCAL.get(ci, (0, 0))
    fx = mx - lx; fy = my - ly
    fy -= fit['dy'][0] * fx + fit['dy'][1] * fy + fit['dy'][2]
    ay = H - 1 - fy
    d_ = mx - cm
    side = 'left rail' if -105 <= d_ <= -65 else 'right rail' if 95 <= d_ <= 135 else 'cell area' if -190 <= d_ <= 190 else 'channel'
    print(f'({mx:.0f},{my:.0f}): column {ci} (centre {cm:.0f}, dx {mx - cm:+.0f}: {side}); acid y {ay:.0f}')
    inst = [(i, c) for i, c in enumerate(cells) if c[0] == ci and c[1] - 60 <= ay <= c[2] + 60]
    for i, (c_, y0, y1) in inst:
        f = tc['flip'][i] if tc.get('flip') else None
        mark = '  <==' if y0 <= ay <= y1 else ''
        # metal y span of this instance (approximate inverse)
        my0 = H - 1 - y1 + ly + fit['dy'][2]; my1 = H - 1 - y0 + ly + fit['dy'][2]
        print(f'   instance {i}: acid y {y0}..{y1} (metal y ~{my0:.0f}..{my1:.0f}), {name(tc["cl"][i])}, flip {f}{mark}')
