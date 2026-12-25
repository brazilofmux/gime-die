# Checks regs86.cells: every register bit FF90-FF9F and the FF22 copy, that the chip has, hangs on ITS clock (both phases, named by regsel86, which is proved against the addresses), on the reset wire and on ITS data bit.
# The data wires' bits come from cells86/latchbits.json (tools/busbits86.py: seeds looked at on the photos), not from the register's place, so a wrong clock or a wrong bit shows. Then: no wire has two bits, and no register has a bit twice.
import collections, contextlib, io, json, os, re, runpy, sys
here = os.path.dirname(os.path.abspath(__file__))
def load(b, text=None):
    p = f'{here}/{b}.cells'
    if text: p = f'{here}/.{b}{os.getpid()}.cells'; open(p, 'w').write(text)
    old, sys.argv = sys.argv, ['x', p, here + '/chip86_wires.csv']
    try:
        with contextlib.redirect_stdout(io.StringIO()): return runpy.run_path(here + '/../tools/extract86.py')
    finally:
        sys.argv = old
        if text: os.remove(p)
SRC = open(here + '/regs86.cells').read(); SEL = load('regsel86')
GATE = {90: '14 11003', 91: '14 11037', 92: '13 13856', 93: '10 15025', 94: '15 10791', 95: '15 11209', 98: '13 13156', 99: '10 13629', '9A': '13 15671', '9C': '15 11559', '9D': '10 13768', '9E': '15 13710', '9F': '15 14200', 22: '14 12490'}
WANT = {'FF90': range(8), 'FF91': (0, 1, 2, 5), 'FF92': range(6), 'FF93': range(6), 'FF94': range(4), 'FF95': range(8), 'FF98': (0, 1, 2, 3, 4, 5, 7), 'FF99': range(8), 'FF9A': range(6), 'FF9C': range(4), 'FF9D': range(8), 'FF9E': range(8), 'FF9F': range(8), 'FF22': range(2, 8)}
CKB = [(p[0][0], p[1][0], p[2][0]) for k, c, r, p in SEL['P'] if k == 'CKB']; BUF = {SEL['fd'](p[1][0]): SEL['fd'](p[0][0]) for k, c, r, p in SEL['P'] if k == 'BUF'}; OUT = {f'{c} {r[0]}': SEL['fd'](p[0][0]) for k, c, r, p in SEL['P']}
def segs(m, n): f = m['fd'](n); return {(tuple(s)) for q in m['par'] if m['fd'](q) == f for s in m['SEG'].get(q, ()) if s[2] - s[1] > 40} | {q for q in m['par'] if m['fd'](q) == f and q[0] == 'W'}
LB = json.load(open(here + '/../cells86/latchbits.json')); LA = {l['id']: l for l in json.load(open(here + '/../cells86/latches.json'))}
KNOWN = {(l['col'], l['rows']['D'] + (-5 if l['flip'] else 5)): LB[str(i)]['bits'][0] for i, l in LA.items() if len(LB[str(i)]['bits']) == 1} | {(16, l['rowC'] + (35 if l['flip'] else -35)): l['bit'] for l in json.load(open(here + '/../cells86/latches16.json'))}
def judge(text):
    R = load('regs86', text); err = []; got = collections.defaultdict(list); lab = [re.search(r'# (FF\w\w) D(.)', l).groups() for l in text.splitlines() if l.startswith('LAT')]; lat = [q for q in R['P'] if q[0] == 'LAT']; rst = {R['fd'](p[2][0]) for k, c, r, p in lat}; one = collections.defaultdict(set); known = 0
    if len(rst) != 1: err.append(('reset', rst))
    for (reg, b), (k, c, rows, p) in zip(lab, lat):
        n = OUT[GATE[int(reg[2:]) if reg[2:].isdigit() else reg[2:]]]
        while n in BUF: n = BUF[n]
        t = [q for q in CKB if SEL['fd'](q[2]) == n]; assert len(t) == 1, (reg, n, t)
        if not segs(R, p[3][0]) & segs(SEL, t[0][1]): err.append((reg, b, 'NOT-clock', p[3][0], t[0][1]))
        if not segs(R, p[4][0]) & segs(SEL, t[0][0]): err.append((reg, b, 'clock', p[4][0], t[0][0]))
        for i in (3, 4): one[reg, i].add(R['fd'](p[i][0]))
        got[reg].append(int(b)); w = KNOWN.get((c, int(rows[5])))
        if w is not None: known += 1
        if w is not None and w != int(b): err.append((reg, b, 'data wire is bit', w))
        one['data', R['fd'](p[5][0])].add(int(b))
    err += [(k, v) for k, v in one.items() if len(v) != 1]; err += [(r, sorted(got[r])) for r in WANT if sorted(got[r]) != list(WANT[r])]; return err, len(lat), known
err, n, known = judge(SRC); print(*err[:40], sep='\n') if err else print(f'ok: {n} latches in {len(WANT)} registers, each on its own clock (both phases), one reset; data bit known from the bus wire in {known}, the rest by place in the register')
bad = bool(err)
def swap(a, b): L = SRC.splitlines(); i, j = (next(k for k, l in enumerate(L) if a_ in l and l.startswith('LAT')) for a_ in (a, b)); s, t = L[i].split('#')[1], L[j].split('#')[1]; L[i] = L[i].split('#')[0] + '#' + t; L[j] = L[j].split('#')[0] + '#' + s; return '\n'.join(L) + '\n'
for t in (swap('FF9D D1', 'FF9D D2'), swap('FF94 D0', 'FF95 D0'), swap('FF9E D5', 'FF9F D5'), SRC.replace('join H6948 V10133', ''), SRC.replace('join V9176 H5871 V16369', 'join V12135 H5871 V16369')): ok = bool(judge(t)[0]) if t != SRC else 0; print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT'); bad |= not ok
sys.exit(bad)
