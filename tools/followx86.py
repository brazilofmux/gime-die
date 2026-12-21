# Follow a net across several traced stitches (trace86d npz files), in metal coordinates.
# usage: followx86.py mx,my [out.png]
# Starting at a metal point, takes the net in every stitch covering it; samples each segment every 40 px and,
# wherever a sample falls inside another stitch (20 px from its edge), joins the net found there. Repeats until
# closed. Prints merged segments and every segment end with whether a via pad (both layers) is within 12 px.
import sys, os, numpy as np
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
def at(n, mx, my, r=5, layer=None):
    # layer 'H' or 'V': look only on that layer (a sample on a crossing must not pick up the crossing wire)
    s = S[n]; x = int((mx - s['ox']) * s['PH']); y = int((my - s['oy']) * s['PH'])
    if not (r <= x < s['Hl'].shape[1] - r and r <= y < s['Hl'].shape[0] - r): return None
    ids = []
    a = r if layer is None else 2     # across the wire: full window only for the starting point
    if layer in (None, 'V'): ids += [s['nH'] + int(v) for v in np.unique(s['Vl'][y - r:y + r + 1, x - a:x + a + 1]) if v]
    if layer in (None, 'H'): ids += [int(h) for h in np.unique(s['Hl'][y - a:y + a + 1, x - r:x + r + 1]) if h]
    return int(s['root'][ids[0]]) if ids else None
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
def follow(mx, my, VERBOSE=False):
    todo = [(n, at(n, mx, my)) for n in S]; todo = [t for t in todo if t[1] is not None]
    seen = set(); allsegs = {}; ends = []; over = False
    while todo:
        n, r = todo.pop()
        if (n, r) in seen: continue
        seen.add((n, r)); allsegs[(n, r)] = sg = segs(n, r)
        if len(seen) > 60: over = True; VERBOSE and print('stopping: net spans too many pieces (over-merge?)'); break
        for kind, c, a, b in sg:
            for t in np.arange(a, b + 1, 40):
                px, py = (t, c) if kind == 'H' else (c, t)
                for m in S:
                    if m == n: continue
                    x0, y0, x1, y1 = S[m]['ext']
                    if x0 + 20 <= px <= x1 - 20 and y0 + 20 <= py <= y1 - 20:
                        rr = at(m, px, py, layer=kind)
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
    follow(_mx, _my, VERBOSE=True)
