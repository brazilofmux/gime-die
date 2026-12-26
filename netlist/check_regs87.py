# Registers of the 1987: every bit of FF90-FF9F and of the FF22 copy that the chip has is one latch, written by ITS register's gate, cleared by the chip reset, fed by ITS data wire.
# Script-made netlist (chip87.csv) against the documented register map. The write gates are proved against the addresses in check_regsel87.py; here the way from each gate to its latches is walked.
# The eight data wires are named by one pin each: an enable latch of FF92 / FF93 (bits 0 to 5), whose bit check_irq87.py ties to the interrupt it enables, and the two timer latches D6, D7 (check_timer87.py).
import collections, copy, random, sys
import blk87
from blk87 import *
GATE = {'FF90': '30,15101', 'FF91': '30,15553', 'FF92': '20,19575', 'FF93': '19,18873', 'FF94': '18,18664', 'FF95': '18,18726', 'FF98': '36,14297', 'FF99': '36,14081', 'FF9A': '33,14710', 'FF9C': '33,14817', 'FF9D': '35,14331', 'FF9E': '28,14290', 'FF9F': '31,15169', 'FF22': '25,15199'}
REG = {     # bit: column, first row of the latch
 'FF90': {0: (31, 18208), 1: (31, 17753), 2: (32, 18132), 3: (31, 17578), 4: (20, 17235), 5: (21, 18040), 6: (25, 14298), 7: (27, 13704)},
 'FF91': {0: (23, 16850), 1: (37, 16043), 2: (37, 16844), 5: (23, 17649)},
 'FF92': {0: (21, 18248), 1: (20, 18350), 2: (20, 18804), 3: (19, 17864), 4: (15, 18177), 5: (17, 17377)},
 'FF93': {0: (17, 20062), 1: (15, 20416), 2: (14, 20239), 3: (19, 18353), 4: (18, 18145), 5: (17, 20900)},
 'FF94': {0: (18, 14405), 1: (16, 15177), 2: (16, 15584), 3: (16, 15001)},
 'FF95': {0: (16, 13918), 1: (17, 13368), 2: (14, 14093), 3: (16, 14512), 4: (15, 17709), 5: (15, 19018), 6: (16, 18276), 7: (18, 14371)},
 'FF98': {0: (21, 13499), 1: (19, 15069), 2: (25, 13773), 3: (19, 15559), 4: (37, 14121), 5: (37, 14680), 7: (21, 14125)},
 'FF99': {0: (20, 13846), 1: (37, 15833), 2: (36, 15001), 3: (29, 13808), 4: (36, 13564), 5: (20, 14754), 6: (20, 15177), 7: (20, 13427)},
 'FF9A': {0: (8, 10300), 1: (4, 11600), 2: (6, 11280), 3: (8, 9880), 4: (3, 11286), 5: (5, 11282)},
 'FF9C': {0: (34, 13637), 1: (34, 14050), 2: (30, 13603), 3: (29, 14682)},
 'FF9D': {0: (34, 14857), 1: (34, 15267), 2: (31, 13776), 3: (29, 16006), 4: (29, 14259), 5: (29, 16431), 6: (27, 16635), 7: (27, 16183)},
 'FF9E': {0: (32, 17722), 1: (32, 16914), 2: (33, 17649), 3: (32, 16880), 4: (33, 16740), 5: (33, 17194), 6: (27, 17058), 7: (33, 16073)},
 'FF9F': {0: (21, 21010), 1: (25, 17898), 2: (25, 18596), 3: (21, 19685), 4: (24, 19714), 5: (21, 20468), 6: (23, 18384), 7: (31, 15798)},
 'FF22': {2: (31, 13340), 3: (29, 13387), 4: (25, 13356), 5: (26, 14159), 6: (26, 13356), 7: (27, 14122)}}
BUS = {0: '21,18528', 1: '20,18070', 2: '20,18524', 3: '19,17584', 4: '15,18457', 5: '17,17097', 6: '16,18000', 7: '18,14095'}
TEST = {('FF91', 1): '37,15962', ('FF91', 2): '36,15550'}      # two bits come through an AND with NOT TEST
GI = {r: pinof(p) for r, p in GATE.items()}; LI = {(r, b): next(i for i, d in enumerate(CL) if d['kind'] == 'LAT' and d['col'] == c and abs(d['rows'][0] - y) < 5) for r, t in REG.items() for b, (c, y) in t.items()}
BI = {b: pinof(p + ',LAT') for b, p in BUS.items()}; TI = {k: pinof(p)[0] for k, p in TEST.items()}; TN = pinof('35,15059')[0]; RI = pinof('14,13603')
def judge(C):
    drv = {}; use = collections.defaultdict(list); two = []; err = []
    for i, d in enumerate(C):
        for j, n in enumerate(d['net']):
            if DRV.get(CL[i]['net'][j]) == (i, j): two += [n] if n in drv else []; drv[n] = (i, j)
            else: use[n].append((i, j))
    def phases(n, inv, seen):              # from a gate through inverters and buffers to the clock cells beside the latches: (clock cell, strobe is low when written)
        out = []
        for i, j in use[n]:
            k = C[i]['kind']
            if (i, j) in seen: continue
            if k in ('INV', 'BUF') and j == 1: out += phases(C[i]['net'][0], inv ^ (k == 'INV'), seen | {(i, j)})
            elif k == 'CKH': out.append((i, inv))
        return out
    rst = C[RI[0]]['net'][RI[1]]; bus = {b: C[i]['net'][j] for b, (i, j) in BI.items()}
    if len(set(bus.values())) != 8: err.append(('data wires', bus))
    owner = {}; nt = C[TN]['net'][0]
    for r in REG:
        g = C[GI[r][0]]['net'][GI[r][1]]; ck = phases(g, 0, frozenset()); hit = set(); sense = {s for _, s in ck}
        if len(sense) != 1: err.append((r, 'strobe senses', sense))
        for b in REG[r]:
            i = LI[r, b]; a = C[i]['net']; m = [k for k, _ in ck if set(C[k]['net'][:2]) == {a[3], a[4]}]
            if len(m) != 1: err.append((r, b, 'clock', m))
            else: hit.add(m[0]); err += [(r, b, 'phase', '')] if a[3] != C[m[0]]['net'][0] else []
            if a[2] != rst: err.append((r, b, 'reset', a[2]))
            t = TI.get((r, b))
            if t is None: d = a[5]
            else:
                q = C[t]['net']; d = q[1]
                if q[0] != a[5] or q[2] != nt: err.append((r, b, 'test gate', q))
            if d != bus[b]: err.append((r, b, 'data', d))
            if i in owner: err.append((r, b, 'latch used twice', owner[i]))
            owner[i] = (r, b)
        if hit != {k for k, _ in ck}: err.append((r, 'clock without a register latch', [(C[k]['col'], C[k]['rows'][0]) for k, _ in ck if k not in hit]))
    for b, n in bus.items():               # what else hangs on the data wires: nothing may drive them but read gates
        if n in drv: err.append(('D%d' % b, 'driven by', C[drv[n][0]]['kind'], C[drv[n][0]]['col'], C[drv[n][0]]['rows'][0]))
    return err, len(owner), {b: sorted({C[i]['kind'] for i, j in use[n]}) for b, n in bus.items()}
if __name__ == '__main__':
    err, n, kinds = judge(CL)
    print(*err, sep='\n') if err else print(f'ok: {n} latches in {len(REG)} registers, each on its own write gate, one reset wire, each data bit one wire')
    lat = [d for d in CL if d['kind'] in ('LAT', 'DLA') and N_('14,13603') in d['net']]; mine = {id(CL[i]) for i in LI.values()}
    rest = [(d['kind'], d['col'], d['rows'][0]) for d in lat if id(d) not in mine and d['col'] >= 14]; print('latches of the lower field on the reset that are in no register:', rest or 'none')
    bad = bool(err) or bool(rest); L = sorted(LI.values()); rnd = random.Random(87); got = tot = 0
    def tryit(f):
        global got, tot, bad
        C = copy.deepcopy(CL); f(C); tot += 1; ok = bool(judge(C)[0]); got += ok; bad |= not ok
        if not ok: print('NOT CAUGHT', f.__name__, f.__defaults__)
    def swap(i, j, a, b):
        def data_or_pin(C, i=i, j=j, a=a, b=b): x, y = C[i]['net'], C[j]['net']; x[a], y[b] = y[b], x[a]
        return data_or_pin
    for i in L:                            # each latch: data pin to another bit, clock pair to another register, clear open
        k = next(q for q, v in LI.items() if v == i); j = rnd.choice([v for q, v in LI.items() if q[1] != k[1] and q not in TI]); tryit(swap(i, j, 5, 5))
        j = rnd.choice([v for q, v in LI.items() if q[0] != k[0]])
        def clocks(C, i=i, j=j): x, y = C[i]['net'], C[j]['net']; x[3:5], y[3:5] = y[3:5], x[3:5]
        tryit(clocks)
        def clear(C, i=i): C[i]['net'][2] = 'open'
        tryit(clear)
        def phase(C, i=i): x = C[i]['net']; x[3], x[4] = x[4], x[3]
        tryit(phase)
    def buses(C, a=N_('19,17584'), b=N_('15,18457')):      # two data wires touch
        for d in C: d['net'] = [a if x == b else x for x in d['net']]
    tryit(buses)
    for a, b in (('FF90', 'FF91'), ('FF9D', 'FF9E'), ('FF94', 'FF95')):
        def gates(C, a=a, b=b): x, y = C[GI[a][0]]['net'], C[GI[b][0]]['net']; x[0], y[0] = y[0], x[0]
        tryit(gates)
    print(f'broken copies caught: {got} of {tot}'); sys.exit(bad)
