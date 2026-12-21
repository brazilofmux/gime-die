# Net tracer v4 for the 1986 50x metal stitches (2-layer Manhattan routing).
#
# usage: trace86d.py stitch.png metal_x0 metal_y0 out_prefix [crop x0 y0 x1 y1 in stitch px]
#
# Observations it is built on (from the clean stitch, 2.52 px per metal px):
#   - vertical wires are the lower layer; their edges stay visible where an upper-layer wire crosses them
#   - horizontal wires are the upper layer (grainy); their edges also continue across crossings
#   - wires are ~18 metal px wide on a ~29-34 metal px pitch; layers connect only through vias (ring pads)
# Method (works at half the stitch resolution, 1.26 px per metal px):
#   1. wire evidence per layer by a matched profile filter across the wire (bright core minus dark flanks),
#      smoothed along the wire, so crossings don't break a wire
#   2. centreline ridges of that evidence -> segments per layer (short gaps along a track are bridged)
#   3. vias by NCC with a via template, non-maximum suppressed
#   4. nets: union of segments that a via touches (one from each layer, or more); an L corner of an H end
#      and a V end with no via is reported as a bend and joined (same-layer jog), flagged
import sys, json, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS = None
from scipy import ndimage as nd
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cellsim import ncc_map

src, mx0, my0, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
im = Image.open(src)
if len(sys.argv) > 8:
    cx0, cy0, cx1, cy1 = map(int, sys.argv[5:9]); im = im.crop((cx0, cy0, cx1, cy1))
    mx0 += cx0 / 2.52; my0 += cy0 / 2.52
g = np.asarray(im.reduce(2), np.float32); PH = 1.26          # px per metal px at this scale
mu = nd.uniform_filter(g, 61); sd = np.sqrt(np.maximum(nd.uniform_filter(g * g, 61) - mu * mu, 1)); n = (g - mu) / sd

WC, WF = 18, 6          # wire core width and flank width (px at this scale); core ~ 22 px wide wire
def profile_kernel():
    k = np.zeros(WC + 2 * WF + 2 * 2); k[2 + WF:2 + WF + WC] = 1.0 / WC
    k[2:2 + WF] = -0.5 / WF; k[2 + WF + WC:2 + 2 * WF + WC] = -0.5 / WF
    return k
k = profile_kernel()
SM = 21                 # smoothing along the wire
Vs = nd.uniform_filter1d(nd.convolve1d(n, k, axis=1), SM, axis=0)   # vertical wires: profile across x
Hs = nd.uniform_filter1d(nd.convolve1d(n, k, axis=0), SM, axis=1)   # horizontal wires: profile across y
TV = float(os.environ.get('TV', 0.6)); TH = float(os.environ.get('TH', 0.6))

def ridges(S, axis, T):
    """centreline pixels: local max across the wire (axis=1 for vertical wires) and above threshold"""
    mx = nd.maximum_filter1d(S, 9, axis=axis)
    return (S >= mx) & (S > T)
Vr = ridges(Vs, 1, TV); Hr = ridges(Hs, 0, TH)
# bridge short gaps along the wire direction, drop specks
Vr = nd.binary_closing(Vr, np.ones((15, 1))); Hr = nd.binary_closing(Hr, np.ones((1, 15)))
Vr = nd.binary_dilation(Vr, np.ones((1, 3))); Hr = nd.binary_dilation(Hr, np.ones((3, 1)))   # tolerate 1-px wobble
Vl, nV = nd.label(Vr); Hl, nH = nd.label(Hr)
def keep_long(lab, n, axis, L):
    sl = nd.find_objects(lab); ok = np.zeros(n + 1, bool)
    for i, s in enumerate(sl, 1):
        if s is not None and (s[axis].stop - s[axis].start) >= L: ok[i] = True
    lab = np.where(ok[lab], lab, 0); lab, n = nd.label(lab > 0); return lab, n
Vl, nV = keep_long(Vl, nV, 0, 20); Hl, nH = keep_long(Hl, nH, 1, 20)
# supply rails: in windows RW px tall, x positions that are almost never dark, in runs >= 20 px wide
RW = 2000                           # rails run the whole column: tall windows separate them from wires
dk = np.percentile(g, 20); bt = np.percentile(g, 80); thr = dk + 0.3 * (bt - dk)
gsx = nd.uniform_filter1d(g, 5, axis=1)
railmask = np.zeros((int(np.ceil(g.shape[0] / RW)), g.shape[1]), bool)
for r in range(railmask.shape[0]):
    w = gsx[r * RW:(r + 1) * RW]
    if w.shape[0] < 100: w = gsx[-RW:]
    ok = (w < thr).mean(0) <= 0.15
    lab, nl = nd.label(ok)
    for s in nd.find_objects(lab):
        if s[0].stop - s[0].start >= 34: railmask[r, s[0]] = True
print('rail columns per window:', [int(m.sum()) for m in railmask][:8], flush=True)
# segments lying mostly on a supply rail are rail texture, not wires: drop them (rails are never signals)
def off_rail(lab, n):
    ys, xs = np.nonzero(lab); l = lab[ys, xs]
    on = railmask[np.minimum(ys // RW, railmask.shape[0] - 1), xs]
    frac = np.bincount(l, weights=on, minlength=n + 1) / np.maximum(np.bincount(l, minlength=n + 1), 1)
    lab = np.where(frac[lab] <= 0.5, lab, 0); lab, n = nd.label(lab > 0, structure=np.ones((3, 3))); return lab, n
nH0, nV0 = nH, nV
Hl, nH = off_rail(Hl, nH); Vl, nV = off_rail(Vl, nV)
print(f'dropped as rail texture: H {nH0 - nH}, V {nV0 - nV}', flush=True)
Vsl = nd.find_objects(Vl); Hsl = nd.find_objects(Hl)

# vias: ring-focused template (high-passed average of real vias), then a radial-profile check:
# a via is dark at the centre (the cut), bright in a ring at r~6-9 px, and falls off at the pad edge (r~12);
# a wire crossing is either bright at the centre or never falls off.
vt = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'via86_template_hp.npy'))
hpf = lambda v: nd.gaussian_filter(v, 1) - nd.gaussian_filter(v, 3)
c = ncc_map(vt - vt.mean(), hpf(g))
TVIA = float(os.environ.get('TVIA', 0.45))
pk = (c == nd.maximum_filter(c, 15)) & (c > TVIA)
vy, vx = np.nonzero(pk); vy = vy + vt.shape[0] // 2; vx = vx + vt.shape[1] // 2
gs = nd.gaussian_filter(g, 0.8); yy_, xx_ = np.mgrid[-14:15, -14:15]; rr_ = np.hypot(yy_, xx_)
rings = [(rr_ >= a) & (rr_ < a + 1.5) for a in np.arange(0, 13, 1.5)]
vias = []
for y, x in zip(vy.tolist(), vx.tolist()):
    if y < 14 or x < 14 or y + 15 > g.shape[0] or x + 15 > g.shape[1]: continue
    w = gs[y - 14:y + 15, x - 14:x + 15]; pr = [w[m].mean() for m in rings]
    pkv = max(pr[3:8])
    # pad edge: the darkest quarter of the outer ring (a via at a wire end has the wire on one side, so the
    # ring's mean need not fall; some sector must)
    edge = np.percentile(w[(rr_ >= 10.5) & (rr_ < 13.5)], 25)
    if pkv - pr[0] >= 18 and pkv - edge >= 10: vias.append((y, x))
par = list(range(1 + nH + nV))
def f(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
# join collinear pieces of the same layer end to end (ridges wobble and break at via pads and crossings)
GAP, OFF = 16, 9
def end_positions(lab, n, along):
    """cross-coordinate of each segment at its start and at its stop (mean over the first/last 8 px along it)"""
    ys, xs = np.nonzero(lab); l = lab[ys, xs]
    a_ = ys if along == 0 else xs; c_ = xs if along == 0 else ys
    o = np.lexsort((a_, l)); l, a_, c_ = l[o], a_[o], c_[o]
    st = np.searchsorted(l, np.arange(1, n + 1)); en = np.searchsorted(l, np.arange(1, n + 1), 'right')
    S0 = np.zeros(n); S1 = np.zeros(n); C0 = np.zeros(n); C1 = np.zeros(n); AL = []; CL = []
    for i in range(n):
        A = a_[st[i]:en[i]]; C = c_[st[i]:en[i]]
        S0[i], S1[i] = A[0], A[-1] + 1
        C0[i] = C[A < A[0] + 8].mean(); C1[i] = C[A >= A[-1] - 7].mean(); AL.append(A); CL.append(C)
    return S0, S1, C0, C1, AL, CL
def collinear(lab, n, along, base):
    S0, S1, C0, C1, a_all, c_all = end_positions(lab, n, along)
    joined = 0
    for i in range(n):
        gap = S0 - S1[i]
        j = np.nonzero((gap >= -3) & (gap <= GAP) & (np.abs(C0 - C1[i]) <= OFF) & (S1 > S1[i]))[0]
        # pieces lying inside this one's span on the same track (stubs at via pads): compare at their start
        inside = np.nonzero((S0 >= S0[i]) & (S1 <= S1[i]) & (np.arange(n) != i))[0]
        if len(inside):
            A_ = a_all[i]; C_ = c_all[i]
            for jj in inside:
                if along == 0 and (pin[i + 1] or pin[jj + 1]): continue
                near = np.abs(A_ - S0[jj]) < 4
                if near.any() and abs(C_[near].mean() - C0[jj]) <= OFF: par[f(base + jj + 1)] = f(base + i + 1); joined += 1
        if along == 0: j = [jj for jj in j if not (pin[i + 1] or pin[jj + 1])]
        for jj in j:
            if jj != i: par[f(base + i + 1)] = f(base + jj + 1); joined += 1
        if along == 1:
            # across a supply rail (a wide continuous vertical metal band): the ridge filter has no dark gap beside
            # the wire there, so H wires seem to stop at both edges of every rail. Bridge only if the whole gap is rail.
            k = np.nonzero((gap > GAP) & (gap <= RAILGAP) & (np.abs(C0 - C1[i]) <= OFF))[0]
            for jj in k:
                c = int(round((C1[i] + C0[jj]) / 2)); xa, xb = int(S1[i]), int(S0[jj])
                if xb - xa < 3: continue
                # local rail test: over a rail every row near the track is bright; over cells the rows between
                # tracks are dark. (Testing the track row alone over-merges: tracks over cells rarely go dark.)
                # or a narrower bright vertical band (a continuous metal-1 wire or strap): bright over a tall
                # window (+-BANDH rows) in nearly every row, for most of the gap's columns. Over cells, metal 1
                # between tracks is bright only locally, so the tall window keeps those from bridging.
                band = gsx[max(c - BANDH, 0):c + BANDH + 1, xa:xb]
                isband = ((band >= thr).mean(0) >= 0.9).mean() >= 0.6 if (xb - xa) <= BANDGAP else False
                if railmask[min(c // RW, railmask.shape[0] - 1), xa:xb].mean() >= 0.6 or isband:
                    par[f(base + i + 1)] = f(base + jj + 1); joined += 1; rail_bridges.append((c, xa, xb))
    return joined
# a via joins at most one wire of each layer: the nearest. Search a cross-shaped window: across a wire +-RA px,
# along it +-RL px (a wire often starts at the pad's edge, past the pad centre)
RA, RL = 5, 14
def inwin(lab, y, x, along):
    hy, hx = (RL, RA) if along == 0 else (RA, RL)
    return [int(v) for v in np.unique(lab[max(y - hy, 0):y + hy + 1, max(x - hx, 0):x + hx + 1]) if v]
# cell columns: between and including a column's two supply rails, vertical metal is the cells' own metal 1
# (straps, pins). A short vertical there is never routing: it must not join two horizontal nets. Mark such
# segments as pins and leave them out of all linking. Column centres from acid1 + the die-wide acid->metal fit.
import json
_cols = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cols86_acid1.json')))
_fit = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'acid86_to_metal.json')))
PINLEN = 250 * PH
pin = np.zeros(nV + 1, bool)
for j, s in enumerate(Vsl, 1):
    mx_ = mx0 + (s[1].start + s[1].stop) / 2 / PH; my_ = my0 + (s[0].start + s[0].stop) / 2 / PH
    if s[0].stop - s[0].start >= PINLEN: continue
    for c_ in _cols:
        cm = 28707 - c_[0]; cm += _fit['dx'][0] * cm + _fit['dx'][1] * my_ + _fit['dx'][2]
        if cm - 190 <= mx_ <= cm + 190: pin[j] = True; break     # cells span about +-190 (rails at -85/+115 lie inside)
print(f'pins (short verticals inside cell columns): {int(pin.sum())}', flush=True)
via_links = []; joining = []
for y, x in vias:
    hs = inwin(Hl, y, x, 1); vs = [v for v in inwin(Vl, y, x, 0) if not pin[v]]
    ids = hs + [nH + v for v in vs]
    # a via is where a route jogs between layers: at least one wire must end at the pad. Where both pass straight
    # through, it is a crossing that looked like a via.
    ends = any(min(abs(Hsl[h - 1][1].start - x), abs(Hsl[h - 1][1].stop - 1 - x)) <= RL for h in hs) or \
           any(min(abs(Vsl[v - 1][0].start - y), abs(Vsl[v - 1][0].stop - 1 - y)) <= RL for v in vs)
    if hs and vs and ends:
        for a in ids[1:]: par[f(a)] = f(ids[0])
        joining.append((y, x))
    via_links.append((y, x, len(hs), len(vs)))
# bends: an end of an H segment within E px of an end of a V segment, no via nearby
RAILGAP = 90; rail_bridges = []
BANDH = int(os.environ.get('BANDH', 80)); BANDGAP = int(os.environ.get('BANDGAP', 60))
WIRE_REF = float(np.median(g[(Hl > 0) | (Vl > 0)]))
jH = collinear(Hl, nH, 1, 0); jV = collinear(Vl, nV, 0, nH)
E = 9; E2 = 16; bends = []; gsm = nd.gaussian_filter(g, 1.5)
vend = []
for j, s in enumerate(Vsl, 1):
    if pin[j]: continue
    ys, xs = s; xm = (xs.start + xs.stop) // 2; vend += [(ys.start, xm, j), (ys.stop - 1, xm, j)]
via_arr = np.array(joining) if joining else np.zeros((0, 2))   # only vias that joined layers block a bend
# a corner is a bend only if neither wire carries on past it: a V broken where an H ends against it (a T or a
# crossing) has a collinear piece on the far side within CONT px; so does an H broken at a V.
CONT = 28
vend_arr = np.array([(a, b, j) for a, b, j in vend]) if vend else np.zeros((0, 3), int)
hend = []
for i, s in enumerate(Hsl, 1):
    ys, xs = s; hend += [((ys.start + ys.stop) // 2, xs.start, i), ((ys.start + ys.stop) // 2, xs.stop - 1, i)]
hend_arr = np.array(hend) if hend else np.zeros((0, 3), int)
def v_continues(vy_, vx_, j):
    o = vend_arr[(vend_arr[:, 2] != j) & (np.abs(vend_arr[:, 1] - vx_) <= OFF) & (np.abs(vend_arr[:, 0] - vy_) <= CONT)]
    return len(o) > 0
def h_continues(ym, hx, i):
    o = hend_arr[(hend_arr[:, 2] != i) & (np.abs(hend_arr[:, 0] - ym) <= OFF) & (np.abs(hend_arr[:, 1] - hx) <= CONT)]
    return len(o) > 0
for i, s in enumerate(Hsl, 1):
    ys, xs = s; ym = (ys.start + ys.stop) // 2
    for hx in (xs.start, xs.stop - 1):
        for vy_, vx_, j in vend:
            if abs(vy_ - ym) <= E2 and abs(vx_ - hx) <= E2:
                if v_continues(vy_, vx_, j) or h_continues(ym, hx, i): continue
                if len(via_arr) and np.min(np.hypot(via_arr[:, 0] - ym, via_arr[:, 1] - hx)) < 2 * E: continue
                if abs(vy_ - ym) > E or abs(vx_ - hx) > E:
                    # wider reach (rounded corners): the L path from the H end to the V end must stay on bright metal
                    xa, xb = sorted((hx, vx_)); ya, yb = sorted((ym, vy_))
                    path = np.r_[gsm[ym, xa:xb + 1], gsm[ya:yb + 1, vx_]]
                    if path.min() < 0.6 * WIRE_REF: continue
                par[f(i)] = f(nH + j); bends.append((ym, hx))
root = np.array([f(i) for i in range(1 + nH + nV)])
nets = len(set(root[1:]))

# render: each net its own colour over the darkened image; vias white, bends red
rng = np.random.default_rng(5); col = rng.integers(70, 256, (1 + nH + nV, 3)); col[0] = 0
rgb = np.stack([np.clip((g - g.min()) / (np.ptp(g) + 1e-6) * 110, 0, 255)] * 3, -1).astype(np.uint8)
lutH = col[root[:nH + 1]]; lutV = col[root[np.r_[0, nH + 1:nH + nV + 1]]]
rgb[Hl > 0] = lutH[Hl[Hl > 0]]; rgb[Vl > 0] = lutV[Vl[Vl > 0]]
for y, x, nh, nv in via_links: rgb[max(y - 3, 0):y + 4, max(x - 3, 0):x + 4] = (255, 255, 255) if nh and nv else (120, 120, 255)
for y, x in bends: rgb[max(y - 3, 0):y + 4, max(x - 3, 0):x + 4] = (255, 0, 0)
Image.fromarray(rgb).save(out + '_nets.png')
np.savez_compressed(out + '_nets.npz', Hl=Hl, Vl=Vl, nH=nH, root=root, vias=np.array(via_links), bends=np.array(bends), rails=np.array(rail_bridges), pin=pin, origin=[mx0, my0], scale=PH)
print(f'collinear joins H {jH} V {jV} (rail bridges {len(rail_bridges)}); H {nH} V {nV} vias {len(vias)} (joining both layers {sum(1 for v in via_links if v[2] and v[3])}) bends {len(bends)} nets {nets}')
