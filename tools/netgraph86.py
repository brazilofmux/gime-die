# Net <-> cell graph around a set of seed nets (two hops): which cell instances each net ends in, and which
# other nets end in those cells. Built on followx86.follow (cross-stitch nets) and the cell instance tables.
# usage: netgraph86.py out.json name=x,y [name=x,y ...]
import sys, os, json, numpy as np
from scipy import ndimage as nd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import followx86 as F
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H = 28708, 24298
cols = json.load(open(f'{G}/tools/cols86_acid1.json')); fit = json.load(open(f'{G}/tools/acid86_to_metal.json'))
cells = json.load(open(f'{G}/cells86/cells2.json')); tc = json.load(open(f'{G}/cells86/types_cells2.json'))
lib = {e['type']: e.get('name') for e in json.load(open(f'{G}/cells86/library.json'))}
dups = {d: e['type'] for e in json.load(open(f'{G}/cells86/library.json')) for d in e.get('dups', [])}
LOCAL = {3: (16, -13), 4: (-22, -13)}
HALFW = 190
by_col = {}
for i, (ci, a, b) in enumerate(cells): by_col.setdefault(ci, []).append((a, b, i))
def colc(ci, my):
    cm = W - 1 - cols[ci][0]; return cm + fit['dx'][0] * cm + fit['dx'][1] * my + fit['dx'][2] + LOCAL.get(ci, (0, 0))[0]
def cell_at(mx, my):
    ci = min(range(len(cols)), key=lambda c: abs(mx - colc(c, my))); cm = colc(ci, my)
    if abs(mx - cm) > HALFW: return None
    ly = LOCAL.get(ci, (0, 0))[1]; fy = my - ly; fy -= fit['dy'][0] * mx + fit['dy'][1] * fy + fit['dy'][2]; ay = H - 1 - fy
    for a, b, i in by_col.get(ci, []):
        if a <= ay <= b: return i
    return None
def inst_box(i):
    ci, a, b = cells[i]; ly = LOCAL.get(ci, (0, 0))[1]
    my0 = H - 1 - b + ly + fit['dy'][2]; my1 = H - 1 - a + ly + fit['dy'][2]; cm = colc(ci, (my0 + my1) / 2)
    return cm - HALFW, my0, cm + HALFW, my1
def tname(i):
    t = tc['cl'][i]; n = lib.get(t) or (f'~{lib.get(dups[t])}' if t in dups else None)
    return f't{t}' + (f' {n}' if n else '')
def real_ends(merged, ends):
    # drop the two ends of a gap along one track (an unbridged rail or crossing): not terminals
    out = []
    for e in ends:
        px, py, kind, c = e[:4]
        mate = any(o is not e and o[2] == kind and abs(o[3] - c) <= 8 and
                   (abs(o[0] - px) <= 90 if kind == 'H' else abs(o[1] - py) <= 90) and (o[0], o[1]) != (px, py) for o in ends)
        if not mate and not e[5]: out.append(e)
    return out
# all (stitch, root) pieces with a segment end inside a box: candidates for "other nets at this cell"
def pieces_in(box):
    x0, y0, x1, y1 = box; out = []
    for n, s in F.S.items():
        ex = s['ext']
        if x1 < ex[0] or x0 > ex[2] or y1 < ex[1] or y0 > ex[3]: continue
        for lab, sl_, base, kind in ((s['Hl'], s['Hs'], 0, 'H'), (s['Vl'], s['Vs'], s['nH'], 'V')):
            for k, sl in enumerate(sl_, 1):
                if sl is None: continue
                if kind == 'H':
                    yy = s['oy'] + (sl[0].start + sl[0].stop) / 2 / s['PH']; pts = [(s['ox'] + sl[1].start / s['PH'], yy), (s['ox'] + sl[1].stop / s['PH'], yy)]
                else:
                    xx = s['ox'] + (sl[1].start + sl[1].stop) / 2 / s['PH']; pts = [(xx, s['oy'] + sl[0].start / s['PH']), (xx, s['oy'] + sl[0].stop / s['PH'])]
                for px, py in pts:
                    if x0 <= px <= x1 and y0 <= py <= y1: out.append((px, py)); break
    return out
VIACONF = float(os.environ.get('VIACONF', 8))   # a net end is a cell connection only with a via this close
def via_dist(px, py):
    best = 1e9
    for n_, s in F.S.items():
        x0, y0, x1, y1 = s['ext']
        if not (x0 <= px <= x1 and y0 <= py <= y1) or not len(s['vias']): continue
        V = s['vias']; best = min(best, float(np.hypot(V[:, 0] / s['PH'] + s['oy'] - py, V[:, 1] / s['PH'] + s['ox'] - px).min()))
    return best
nets = []          # dicts: name, seed, seen, segs, ends[(x,y,inst)]
def net_of(name, x, y):
    for n in nets:
        for st in F.S:
            r = F.at(st, x, y)
            if r is not None and (st, r) in n['seen']: return n, False
    merged, ends, seen, over = F.follow(x, y)
    if not merged: return None, False
    ends = real_ends(merged, ends)
    E = []; U = []
    for e in ends:
        c_ = cell_at(e[0], e[1]); v_ = via_dist(e[0], e[1])
        (E if (c_ is not None and v_ <= VIACONF) else U).append((round(e[0]), round(e[1]), c_ if v_ <= VIACONF else None))
        if c_ is not None and v_ > VIACONF: U[-1] = (round(e[0]), round(e[1]), c_)
    n = dict(name=name, seed=(round(x), round(y)), seen=seen, nseg=len(merged), over=over,
             ends=E, unconfirmed=U, segs=[list(map(int, m[1:])) + [m[0]] for m in merged])
    nets.append(n); return n, True
if sys.argv[2].startswith('cells='):
    # seed with cell instances directly: hop 1 = these cells
    hop1 = sorted(int(v) for v in sys.argv[2][6:].split(','))
else:
    seeds = [(a.split('=')[0], *map(float, a.split('=')[1].split(','))) for a in sys.argv[2:]]
    for name, x, y in seeds: net_of(name, x, y)
    hop1 = sorted({i for n in nets for (_, _, i) in n['ends'] if i is not None})
print('select-net cells:', [(i, tname(i)) for i in hop1], flush=True)
for i in hop1:
    for (px, py) in pieces_in(inst_box(i)):
        if via_dist(px, py) > VIACONF: continue
        n, new = net_of(f'n{len(nets)}', px, py)
        if n is not None and new and (n['over'] or n['nseg'] > 80): n['note'] = 'large: power or over-merge'
print(f'{len(nets)} nets')
inst_nets = {}
for k, n in enumerate(nets):
    for (_, _, i) in n['ends']:
        if i is not None: inst_nets.setdefault(i, set()).add(k)
for k, n in enumerate(nets):
    cs = sorted({i for (_, _, i) in n['ends'] if i is not None})
    uc = sorted({i for (_, _, i) in n['unconfirmed'] if i is not None})
    print(f"{n['name']:>6} seed {n['seed']} segs {n['nseg']}{' ' + n.get('note', '') if n.get('note') else ''}: cells {[(i, tname(i)) for i in cs]}  unconfirmed {[(i, tname(i).split()[0]) for i in uc]}")
json.dump(dict(nets=[{k: (list(v) if k == 'seen' else v) for k, v in n.items()} for n in nets],
               inst={str(i): sorted(v) for i, v in inst_nets.items()}, names={str(i): tname(i) for i in inst_nets}),
          open(sys.argv[1], 'w'), default=str)
