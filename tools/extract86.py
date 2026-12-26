# From a list of cells (kind, column, pin rows: read from the transistor photo) and the wires of netlist86.py to a gate netlist.
# usage: extract86.py block.cells wires.csv [out.v module [open]]      Prints each cell with the wire on every pin; '?' = no wire found there.
# TRI bus enable data: switchable driver, one of several on its wire, so it is not counted as THE driver of it.
# MUX4 out select1 select2 and the data for select1,select2 = 11 01 10 00.
# CKB inverse-output true-output input: two-phase clock buffer.
# Needs wires.json beside wires.csv.
# A fifth word 'open' gives every gate output the name o_... and leaves the wire itself an input: for latches, whose gates feed each other.
# Pieces of wire left and right of a cell on one pin row are one wire (the pin joins them); every such join is printed.
import os, sys, csv, json, collections
SP, WR = sys.argv[1:3]; W = collections.defaultdict(list)
for r in csv.DictReader(open(WR)): W[int(r['column'])].append((int(r['row']), int(r['from']), int(r['to']), float(r['via']), r['net'], int(r['length'])))
par = {}; LEN = {}; CC = [24802, 23907, 23013, 22081, 21099, 20062, 19050, 17907, 16784, 15193, 14031, 12943, 11813, 10478, 9368, 8145, 7044, 5897, 4972, 3979]
def fd(a):
    par.setdefault(a, a)
    while par[a] != a: a = par[a]
    return a
def on(c, y):                                      # long wires on the row: those that leave the cell
    q = {}
    for r, a, b, v, n, l in W[c]:
        LEN[n] = l
        if abs(r - y) <= 9 and (a < -150 or b > 150 or l > 260): q[n] = max(q.get(n, 0), v)
    return q
SEG = json.load(open(WR[:-4] + '.json'))
for n, v in SEG.items(): LEN[n] = int(sum(s[2] - s[1] for s in v))            # stitches overlap: only a rough length, corrected below for wires on a cell
TXT = [l.split('#')[0].split() for l in open(SP)]; TXT = [t for t in TXT if t]; P = []; J = []
cells = [t for t in TXT if t[0] not in ('join', 'cut', 'pin')]
for t in TXT:                                      # cut V x y / cut H y x: the tracer ran two wires together there; every piece is put on the side it touches
    if t[0] != 'cut': continue
    d, c0, m = t[1], int(t[2]), int(t[3]); hit = [(n, s) for n, v in SEG.items() for s in v if s[3] == d and abs(s[0] - c0) < 8 and s[1] < m < s[2]]
    assert len(hit) == 1, ('cut', t, hit)
    n, s0 = hit[0]; rest = [s for s in SEG[n] if s != s0]; side = [[[s0[0], s0[1], m - 8, d]], [[s0[0], m + 8, s0[2], d]]]
    tch = lambda a, b: a[3] != b[3] and b[1] - 14 <= a[0] <= b[2] + 14 and a[1] - 14 <= b[0] <= a[2] + 14 or a[3] == b[3] and abs(a[0] - b[0]) < 12 and a[1] < b[2] + 40 and b[1] < a[2] + 40
    while rest:
        k = [(s, i) for s in rest for i in (0, 1) if any(tch(s, q) for q in side[i])]
        if not k: break
        side[k[0][1]].append(k[0][0]); rest.remove(k[0][0])
    SEG[n] = side[0] + rest; SEG[n + 'b'] = side[1]; LEN[n + 'b'] = int(sum(s[2] - s[1] for s in side[1]))
    low = lambda y, a, b: any(s[3] == 'H' and abs(s[0] - y) < 9 and s[1] <= b and a <= s[2] for s in side[1])
    for c in W: W[c] = [(r, a, b, v, n + 'b' if q == n and low(r, a + CC[c], b + CC[c]) else q, l) for r, a, b, v, q, l in W[c]]
for v in W.values():
    for q in v: LEN[q[4]] = q[5]
for t in TXT:                                      # joints read by eye, listed in the cells file
    if t[0] == 'join':
        for n in t[1:]: assert n in LEN, 'no such wire: ' + n
        for n in t[2:]: par[fd(t[1])] = fd(n)
PIN = {(t[1], t[2]): t[3] for t in TXT if t[0] == 'pin'}   # pin col row wire: wire found by eye
for w in PIN.values(): LEN.setdefault(w, 0)
nj = sum(t[0] == 'join' for t in TXT)
for k, c, *rows in cells:
    pins = []
    for y in map(int, rows):
        q = on(int(c), y); n = sorted(q, key=lambda n: -LEN[n]); [fd(m) for m in n]
        if (c, str(y)) in PIN: q = {PIN[c, str(y)]: 1}; n = list(q); fd(n[0])
        for m in n[1:]:
            if fd(m) != fd(n[0]): J.append((c, y, n[0], m)); par[fd(m)] = fd(n[0])
        pins.append((n[0], max(q.values())) if n else (None, 0))
    P.append((k, int(c), rows, pins))
root = collections.defaultdict(set); [root[fd(n)].add(n) for n in list(par)]
SEQ = ('FF', 'TFF', 'DFF', 'RFF', 'LAT', 'SFF', 'DLA', 'TRI')            # TFF inverse Q clear clock (toggles) / DFF inverse Q D clock / RFF inverse Q clear CK NOT-CK D / LAT Q inverse clear two phases D / SFF inverse Q set clear clock (toggles) / DLA Q D clock (latch)
NO = lambda k: range(1) if k == 'DLA' else range(0) if k == 'TRI' else range(2) if k in SEQ + ('CKB',) else range(3, 11) if k == 'DEC8' else range(1)      # which pins drive
name = {k: max(v, key=lambda n: LEN[n]) for k, v in root.items()}; nm = lambda n: name[fd(n)] if n else '?'
if __name__ == '__main__':
    print('joined by a pin:', *(f'{c}:{y} {a}={b}' for c, y, a, b in J))
    for k, c, rows, pins in P: print(f'{k:6}{c:3} ' + ' '.join(f'{y}:{nm(n)}' + ('' if v >= .3 else '~') for y, (n, v) in zip(rows, pins)))
    drv = {fd(p[0]) for k, c, rows, pins in P for p in (pins[i] for i in NO(k)) if p[0]}
    use = collections.defaultdict(list)
    for k, c, rows, pins in P:
        for y, (n, v) in [q for i, q in enumerate(zip(rows, pins)) if i not in NO(k)]: use[fd(n) if n else None].append(f'{c}:{y}')
    print('used but not driven here:', *(f'{name[f] if f else "?"}({",".join(u)})' for f, u in use.items() if f not in drv))
    print('driven, no user here:', *(name[f] for f in drv if f not in use))
    many = collections.Counter(fd(p[0]) for k, c, rows, pins in P for p in (pins[i] for i in NO(k)))
    print('wires with two drivers (must be none):', *(name[f] for f, n in many.items() if n > 1)); print(len(P), 'cells,', nj, 'joints by eye')
    if len(sys.argv) > 3:                          # structural Verilog: gates only, the flip-flops' outputs and all outside wires are inputs
        o, mod = sys.argv[3:5]; gd = [nm(p[i][0]) for k, c, r, p in P if k not in SEQ for i in NO(k)]; op = 'o_' if len(sys.argv) > 5 else ''; ins = sorted({nm(n) for k, c, r, p in P if k not in SEQ for i, (n, v) in enumerate(p) if i not in NO(k)} - (set() if op else set(gd))); F = [(k, c, r, [nm(n) for n, v in p]) for k, c, r, p in P if k in SEQ]
        with open(o, 'w') as f:
            print(f'// Made by tools/extract86.py from {os.path.basename(SP)}: the wires as traced on the photos of the 1986 chip. Do not edit.\n// Flip-flops (column first row: inverse Q clear D clock):', file=f)
            for k, c, r, p in F: print('//  ', *[k][:k != 'FF'], c, r[0] + ':', *p, file=f)
            print(f'module {mod}(input {", ".join(ins)}, output {", ".join(op + g for g in gd)});', file=f)
            for k, c, r, p in P:
                if k in SEQ: continue
                a = [nm(n) for n, v in p]
                if k == 'DEC8': print(f'  dec8 d{c}_{r[0]}({", ".join(a[:3] + [op + x for x in a[3:]])});', file=f); continue
                if k == 'CKB': print(f'  assign {op}{a[0]} = ~{a[2]}; assign {op}{a[1]} = {a[2]};  // {c} {r[0]}', file=f); continue
                e = {'XOR': f'{a[1]} ^ {a[2]}' if k == 'XOR' else '', 'NAND': f'~&{{{", ".join(a[1:])}}}', 'AND': f'&{{{", ".join(a[1:])}}}', 'INV': f'~{a[1]}', 'BUF': a[1], 'OR': '|{' + ', '.join(a[1:]) + '}', 'MUX': f'{a[1]} ? {a[-1]} : {a[-2]}', 'MUX4': '{2} ? ({1} ? {3} : {4}) : ({1} ? {5} : {6})'.format(*(a + 7 * [''])), 'NOR': f'~|{{{", ".join(a[1:])}}}', 'AOI21': f'~({a[1]} | ({" & ".join(a[2:])}))', 'AOI22': f'~(({a[1]} & {a[2]}) | ({a[3]} & {a[4]}))' if k == 'AOI22' else '', 'AOI211': f'~(({" & ".join(a[1:3])}) | {" | ".join(a[3:])})', 'OAI211': f'~(({" | ".join(a[1:3])}) & {" & ".join(a[3:])})', 'OAI21': f'~({a[1]} & ({" | ".join(a[2:])}))'}[k]
                print(f'  assign {op}{a[0]} = {e};  // {c} {r[0]}', file=f)
            print('endmodule', file=f)
