# Follow a net across several traced stitches (trace86d npz files), in metal coordinates.
# usage: followx86.py mx,my [H|V]
# Starting at a metal point, takes the net in every stitch covering it; samples each segment every 40 px and,
# wherever a sample falls inside another stitch (20 px from its edge), joins the net found there. Repeats until
# closed. Prints merged segments and every segment end with whether a via pad (both layers) is within 12 px.
import sys, os, json, numpy as np
from scipy import ndimage as nd
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ST = ['strip22e', 'west22', 'westW', 'south22', 'eastA', 'eastB', 'northW', 'w1n', 'w1s', 'w2n', 'w2s', 'w3n', 'w3s']
S = {}
for n in ST:
    f = f'{G}/tiles86/{n}_nets.npz'
    if not os.path.exists(f): continue
    z = np.load(f); Hl, Vl = z['Hl'], z['Vl']; ox, oy = z['origin']; PH = float(z['scale'])
    S[n] = dict(Hl=Hl, Vl=Vl, nH=int(z['nH']), root=z['root'], ox=float(ox), oy=float(oy), PH=PH,
                Hs=nd.find_objects(Hl), Vs=nd.find_objects(Vl), vias=z['vias'],
                ext=(ox, oy, ox + Hl.shape[1] / PH, oy + Hl.shape[0] / PH))
_f = f'{G}/tiles86/seams.json'; SEAM = json.load(open(_f)) if os.path.exists(_f) else {}
def conv(n, m, x, y):
    # the same place on the die, from stitch n's coordinates to stitch m's (seams86.py)
    for a, b, s in ((n, m, 1), (m, n, -1)):
        q = SEAM.get(f'{a}:{b}')
        if q: u, v = (x - q['x0']) / 1000, (y - q['y0']) / 1000; return tuple(p + s * (c[0] + c[1] * u + c[2] * v) for p, c in ((x, q['dx']), (y, q['dy'])))
    return x, y
def at(n, mx, my, r=5, layer=None):
    # layer 'H' or 'V': look only on that layer (a sample on a crossing must not pick up the crossing wire)
    s = S[n]; x = int((mx - s['ox']) * s['PH']); y = int((my - s['oy']) * s['PH'])
    if not (r <= x < s['Hl'].shape[1] - r and r <= y < s['Hl'].shape[0] - r): return None
    ids = []
    a = r if layer is None else 2     # across the wire: full window only for the starting point
    if layer in (None, 'V'): ids += [s['nH'] + int(v) for v in np.unique(s['Vl'][y - r:y + r + 1, x - a:x + a + 1]) if v]
    if layer in (None, 'H'): ids += [int(h) for h in np.unique(s['Hl'][y - a:y + a + 1, x - r:x + r + 1]) if h]
    return int(s['root'][ids[0]]) if ids else None
def centreline(n, r, step=40):
    # (kind, x, y) along every wire of a net, on the wire itself: long wires lean 10-15 px, so a straight line
    # through the middle of the bounding box runs beside them near the ends
    s = S[n]; out = []
    for k in np.nonzero(s['root'] == r)[0]:
        if k == 0: continue
        h = k <= s['nH']; sl = (s['Hs'][k - 1] if h else s['Vs'][k - s['nH'] - 1]); lab = (s['Hl'] if h else s['Vl'])[sl] == (k if h else k - s['nH'])
        if h: lab = lab.T
        d = int(step * s['PH']); L = lab.shape[0]
        for t in sorted(set(range(min(6, L - 1), L, d)) | {max(L - 7, 0)}):
            c = np.nonzero(lab[t])[0]
            if len(c): u = c.mean() + .5; x, y = (sl[1].start + t, sl[0].start + u) if h else (sl[1].start + u, sl[0].start + t); out.append(('H' if h else 'V', s['ox'] + x / s['PH'], s['oy'] + y / s['PH']))
    return out
def segs(n, r):
    s = S[n]; out = []
    for k in np.nonzero(s['root'] == r)[0]:
        if k == 0: continue
        if k <= s['nH']:
            sl = s['Hs'][k - 1]; y = s['oy'] + (sl[0].start + sl[0].stop) / 2 / s['PH']
            out.append(('H', round(y), round(s['ox'] + sl[1].start / s['PH']), round(s['ox'] + sl[1].stop / s['PH'])))
        else:
            sl = s['Vs'][k - s['nH'] - 1]; x = s['ox'] + (sl[1].start + sl[1].stop) / 2 / s['PH']
            out.append(('V', round(x), round(s['oy'] + sl[0].start / s['PH']), round(s['oy'] + sl[0].stop / s['PH'])))
    return out
# Same-layer corners the tracer misses (it splits metal into H and V runs), checked by eye: (point, layer) = (point, layer)
JOINS = [((19900, 14730), 'H', (19700, 14797), 'H')]      # yellow ROM select wire: metal-2 jog at x 19785
def follow(mx, my, VERBOSE=False, layer=None):
    # On a crossing the two layers are different wires: without a layer, take the one found in the first stitch, not both.
    if layer is None:
        for n in S:
            v, h = at(n, mx, my, layer='V'), at(n, mx, my, layer='H')
            if v is not None or h is not None:
                layer = 'V' if v is not None else 'H'
                if v is not None and h is not None and v != h: print(f'note: ({mx:.0f},{my:.0f}) is on two crossing wires; following the vertical one (give H or V to choose)', file=sys.stderr)
                break
    todo = [(n, at(n, mx, my, layer=layer)) for n in S]; todo = [t for t in todo if t[1] is not None]
    jn = [({(n, at(n, *p, layer=a)) for n in S}, {(n, at(n, *q, layer=b)) for n in S}) for p, a, q, b in JOINS]
    seen = set(); allsegs = {}; ends = []; over = False
    while todo:
        n, r = todo.pop()
        if (n, r) in seen: continue
        seen.add((n, r)); allsegs[(n, r)] = sg = segs(n, r)
        for A, B in jn:
            if (n, r) in A or (n, r) in B: todo += [t for t in A | B if t[1] is not None]
        if len(seen) > 60: over = True; VERBOSE and print('stopping: net spans too many pieces (over-merge?)'); break
        for kind, px, py in centreline(n, r):
            for m in S:
                if m == n: continue
                x0, y0, x1, y1 = S[m]['ext']; qx, qy = conv(n, m, px, py)
                if x0 + 12 <= qx <= x1 - 12 and y0 + 12 <= qy <= y1 - 12:
                    rr = at(m, qx, qy, layer=kind)
                    if rr is not None and (m, rr) not in seen:
                        todo.append((m, rr))
                        if os.environ.get('WHY'): print(f'  link {n}:{r} -> {m}:{rr} at {kind} ({px:.0f},{py:.0f})')
    # merge segments seen in several stitches (same kind, same track within 6 px, overlapping span)
    flat = sorted(set(s for v in allsegs.values() for s in v))
    merged = []
    for kind, c, a, b in flat:
        for m_ in merged:
            if m_[0] == kind and abs(m_[1] - c) <= 6 and a <= m_[3] + 10 and b >= m_[2] - 10:
                m_[2] = min(m_[2], a); m_[3] = max(m_[3], b); break
        else: merged.append([kind, c, a, b])
    merged = [m for m in merged if m[3] - m[2] >= 25]
    if VERBOSE: print(f'net from ({mx:.0f},{my:.0f}): pieces {sorted(seen)}')
    for kind, c, a, b in sorted(merged, key=lambda m: (m[0], m[1])):
        if VERBOSE: print(f'   {kind} {"y" if kind == "H" else "x"}={c} {"x" if kind == "H" else "y"}={a}..{b}')
    # ends: an end is open if no other merged segment touches it; report nearest pad in any stitch
    def pad_near(px, py):
        best = None
        for n, s in S.items():
            x0, y0, x1, y1 = s['ext']
            if not (x0 <= px <= x1 and y0 <= py <= y1): continue
            V = s['vias']
            if not len(V): continue
            d = np.hypot(V[:, 0] / s['PH'] + s['oy'] - py, V[:, 1] / s['PH'] + s['ox'] - px); k = int(np.argmin(d))
            if best is None or d[k] < best[0]: best = (round(float(d[k]), 1), bool(V[k, 2] and V[k, 3]))
        return best
    if VERBOSE: print('open ends (not touching another segment of the net):')
    for kind, c, a, b in merged:
        for e in (a, b):
            px, py = (e, c) if kind == 'H' else (c, e)
            touch = any(not (m[0] == kind and m[1] == c and m[2] == a) and
                        ((m[0] == 'H' and abs(m[1] - py) <= 14 and m[2] - 14 <= px <= m[3] + 14) or
                         (m[0] == 'V' and abs(m[1] - px) <= 14 and m[2] - 14 <= py <= m[3] + 14)) for m in merged)
            if not touch:
                edge = any(abs(px - S[n]['ext'][0]) < 30 or abs(px - S[n]['ext'][2]) < 30 or abs(py - S[n]['ext'][1]) < 30 or abs(py - S[n]['ext'][3]) < 30 for n, _ in seen)
                ends.append((px, py, kind, c, pad_near(px, py), edge))
                if VERBOSE: print(f'   ({px},{py}) end of {kind} {c}: pad {pad_near(px, py)}{"  [at a stitch edge]" if edge else ""}')

    return merged, ends, seen, over
if __name__ == '__main__':
    _mx, _my = map(float, sys.argv[1].split(','))
    follow(_mx, _my, VERBOSE=True, layer=next((a for a in sys.argv[2:] if a in 'HV'), None))
