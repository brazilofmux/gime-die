# How much of each chip is named as a definite part?  usage: coverage.py [git-revision]
# Text search over NOTES.md and verilog/: "<part word> [column] C Y", further rows after it, and "column C Y-Y" spans.
# Counts logic cells (memories, font ROM, pads, taps left out) that hold such a row. Cells tile the columns, so any row
# lands in some cell; the check that rows are read right and put on the right chip is that cited spans sit on cell edges.
# Bare "C Y" pairs without a part word (tables, chains with arrows) count only if Y is the exact top edge of a 1987 cell (2 px), and
# not on lines that call something open. Only the 1987 map gives its edges in these coordinates.
# It measures what is written down, not what is proved. Same script on two revisions = a fair comparison.
import sys, os, re, csv, json, subprocess, collections
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rev = sys.argv[1] if len(sys.argv) > 1 else None
def git(*a): return subprocess.run(['git', '-C', G, *a], capture_output=True).stdout.decode('utf8', 'replace')
def text(p): return git('show', f'{rev}:{p}') if rev else open(f'{G}/{p}', encoding='utf8', errors='replace').read()
files = git('ls-tree', '-r', '--name-only', rev, 'verilog').split() if rev else ['verilog/' + f for f in os.listdir(f'{G}/verilog')]

# --- cell maps, metal coordinates: chip -> [(column, y0, y1)]
W, H = 28708, 24298
fit = json.load(open(f'{G}/tools/acid86_to_metal.json')); cols = json.load(open(f'{G}/tools/cols86_acid1.json'))
raw = json.load(open(f'{G}/cells86/cells2.json')); typ = json.load(open(f'{G}/cells86/types_cells2.json'))['cl']
CUT = {(int(r['column']), int(r['acid_y0'])): r for r in csv.DictReader(open(f'{G}/maps/cuts86.csv'))}   # glued cells, cut by hand (glued86.py)
_n = []
for (c, a, b), t in zip(raw, typ):
    r = CUT.get((c, a)); Y = [a] + [int(y) for y in r['cuts'].split()] + [b] if r else [a, b]
    _n += [((c, u, v), int(k)) for u, v, k in zip(Y, Y[1:], r['parts'].split() if r else [t])]
raw, typ = zip(*_n)
C86 = []
for (c, a0, a1), t in zip(raw, typ):
    if a1 - a0 < 30 or t == 434: continue
    x = W - 1 - cols[c][0]; f = lambda a: (lambda y: y + fit['dy'][0] * x + fit['dy'][1] * y + fit['dy'][2])(H - 1 - a)
    C86.append((c, f(a1), f(a0)))
C87 = []
for r in csv.reader(open(f'{G}/maps/cells87.csv')):
    if r[0].isdigit() and int(r[3]) - int(r[2]) >= 30 and r[4] != '434': C87.append((int(r[0]), int(r[2]), int(r[3])))
CELLS = {'1986': C86, '1987': C87}

# --- cited rows
PART = r'(?:X?N?AND\d*|X?N?OR\d*|AOI\d*|OAI\d*|INV|inverter|latch|flip-flop|buffer|switch|driver|selector|gate|cell|stage|adder|counter|decoder|comparator)s?'
NUM = r'\d{4,5}(?:\s?(?:-|to)\s?\d{4,5})?'
RX = re.compile(rf'(?:\b{PART}\b[^|;:.\d]{{0,18}}?(?:column |col )?|\bcolumns? |(?<![\w ])c(?=\d)|(?<= )c(?=\d))(\d{{1,2}}),? (?:{PART},?(?: \(?(?:input|output|out|in|of|row|rows|at))? |(?:rows?|input|output|inputs) )?({NUM}(?:(?:,| and|/| \([^)]{{0,20}}\),) ?{NUM})*)')
BARE = re.compile(r'(?<![\d.,/(-])\b(\d{1,2}) (\d{4,5})(?![\d]| ?px)')
EDGE = {(c, y0 + d) for c, y0, y1 in C87 for d in range(-2, 3)}; SKIP = re.compile(r'\bOPEN\b|\bNOT READ\b|[Nn]ot (?:read|named|checked|followed)|LEAD|[Ss]till open|gaps?\b')
bare = collections.Counter()
def tops(s):
    if SKIP.search(s): return
    for m in BARE.finditer(s):
        c, y = int(m[1]), int(m[2])
        for d in (0, 40, 700, 1700): bare[d] += (c, y + d) in EDGE
        if (c, y) in EDGE: yield c, y + 15, y + 15
LIST = re.compile(r'\b[Cc]olumns (\d{1,2} \d{4,5}(?:(?:, | and |, and )\d{1,2} \d{4,5})+)')
def cites(s):
    for m in LIST.finditer(s):                    # "columns 10 14064, 10 15935, 9 17224"
        for c, y in re.findall(r'(\d{1,2}) (\d{4,5})', m[1]): yield int(c), int(y), int(y)
    for m in RX.finditer(s):
        for n in re.findall(NUM, m[2]):
            y = [int(v) for v in re.findall(r'\d{4,5}', n)]
            if len(y) == 1 or 0 < y[1] - y[0] < 900: yield int(m[1]), y[0], y[-1]
# Which chip?  The layouts decide where they can: only the 1987 has columns above 19, its columns 0-13 lie in the upper half
# and 14-37 in the lower half. Rows that fit both go with the votes of their line, else of their section, else the one chip its
# title names, else the years named in it, else the heading.
def sure(c, y):
    if c > 19: return '1987'
    return '1986' if (y > 12000 if c < 14 else y < 13000) else None
out = {'1986': set(), '1987': set()}; how = collections.Counter()
sec = []; secs = [sec]
for l in text('NOTES.md').split('\n'):
    if l.startswith('#') or re.match(r' {4,10}- \*\*', l): sec = []; secs.append(sec)
    sec.append(l)
def vote(c): return c.most_common(1)[0][0] if c and (len(c) == 1 or c.most_common(2)[0][1] > 2 * c.most_common(2)[1][1]) else None
for sec in secs:
    L = [list(cites(l)) for l in sec]; V = [collections.Counter(filter(None, (sure(c, a) for c, a, b in x))) for x in L]
    S = vote(sum(V, collections.Counter()))
    old = '1986' if sec and sec[0].startswith('##') and '1987' not in sec[0] else None    # the notes' plain sections are 1986 work
    hy = set(re.findall(r'\b(198[67])\b', sec[0])) if sec else set(); one = hy.pop() if len(hy) == 1 else None    # heading names one chip
    yr = vote(collections.Counter(re.findall(r'\b(198[67])\b', ' '.join(sec))))
    for x, v in zip(L, V):
        for c, a, b in x:
            for k, chip in (('place', sure(c, a)), ('line', vote(v)), ('section', S), ('title', one), ('year', yr), ('heading', old), ('dropped', None)):
                if chip or k == 'dropped': break
            how[k] += 1
            if chip: out[chip].add((c, a, b))
T87 = set()
for l in text('NOTES.md').split('\n'): T87 |= set(tops(l)) if '1986' not in l or '1987' in l else set()
for f in files:
    if f.endswith('.v') and '87' in f:
        for l in text(f).split('\n'): T87 |= set(tops(l))
print('bare pairs on a 1987 cell top:', bare[0], '; the same pairs shifted by 40, 700, 1700 px:', bare[40], bare[700], bare[1700])
out['1987'] |= T87
for f in files:
    if f.endswith('.v'):
        for t in cites(text(f)): out[sure(t[0], t[1]) or ('1987' if '87' in f else '1986')].add(t)
print('chip decided by:', dict(how))

# 1986 latches are cited by their number in cells86/latches.json: count those with a known data bit
if not rev or 'cells86/latchbits.json' in git('ls-tree', '-r', '--name-only', rev):
    B = json.loads(text('cells86/latchbits.json'))
    for l in json.load(open(f'{G}/cells86/latches.json')):
        b = B.get(str(l['id']), {})
        if b.get('bits') or b.get('how'): m = sorted(l['rows'].values()); m = m[len(m) // 2]; out['1986'].add((l['col'], m, m))

def hits(cells, cc):                              # one cell per row: the one it is deepest inside, or 6 px off at most
    e = collections.defaultdict(list); r = set()
    for i, (c, a, b) in enumerate(cells): e[c].append((a, b, i))
    for c, a, b in cc:
        m = (a + b) / 2; best = max(((min(m - y0, y1 - m), i) for y0, y1, i in e[c]), default=(-99, 0))
        if best[0] >= -6: r.add(best[1])
    return r
def aligned(cells, cc, d=0):                      # share of cited spans with both ends on cell edges (within 20 px)
    e = collections.defaultdict(list)
    for c, a, b in cells: e[c].append((a, b))
    sp = [(c, a + d, b + d) for c, a, b in cc if b > a]
    return sum(any(abs(a - x) < 20 for x, _ in e[c]) and any(abs(b - y) < 20 for _, y in e[c]) for c, a, b in sp) / max(1, len(sp)), len(sp)
for chip, cells in CELLS.items():
    h = hits(cells, out[chip]); area = sum(cells[i][2] - cells[i][1] for i in h) / sum(c[2] - c[1] for c in cells)
    other = CELLS['1987' if chip == '1986' else '1986']
    a, n = aligned(cells, out[chip]); o = aligned(other, out[chip])[0]; r = sum(aligned(cells, out[chip], d)[0] for d in (-1700, -900, 900, 1700)) / 4
    print(f'{chip}: {len(out[chip])} rows cited, {len(h)} of {len(cells)} cells named = {len(h)/len(cells):.0%} ({area:.0%} by area). '
          f'Check: {a:.0%} of {n} spans sit on cell edges (on the other chip {o:.0%}, shifted {r:.0%})')
