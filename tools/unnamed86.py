# The 1986's logic cells that NOTES.md and verilog/ never name, by cell type.  usage: unnamed86.py [out.csv]
# In the csv: named = 2 named as a part, 1 = a row of it is mentioned, 0 = nothing found.
# Uses coverage.py's reading of the notes (which misses cells named only as a group), so a cell here is "not cited", not "unknown".
import runpy, sys, os, csv, json, collections, io, contextlib
G = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); a = sys.argv[1:]; sys.argv = ['coverage.py']
with contextlib.redirect_stdout(io.StringIO()): N = runpy.run_path(f'{G}/tools/coverage.py')
cells, h = N['C86'], N['hits'](N['C86'], N['out']['1986'])
types = [t for (c, a0, a1), t in zip(N['raw'], N['typ']) if a1 - a0 >= 30 and t != 434]
rows = [(c, round(y0), round(y1), t, i in h) for i, ((c, y0, y1), t) in enumerate(zip(cells, types))]
# second, looser look: any row number inside the cell whose nearest column number before it, on the same line, is this column.
# Weaker: a wire that only passes over the cell counts too, unless the text says "over" / "across".
import re, glob
near = collections.defaultdict(set)
for l in N['text']('NOTES.md').split('\n') + [l for f in glob.glob(f'{G}/verilog/*.v') if '87' not in f for l in open(f)]:
    for m in re.finditer(r'(?<![\d.,(])\b(\d{4,5})\b(?! ?px)', l):
        pre = l[max(0, m.start() - 60):m.start()]; k = re.findall(r'\bcolumns? (\d{1,2})\b|(?:^|[ (|;,])(\d{1,2}) (?=\d{4,5})', pre)
        if k and not re.search(r'(?:\bV|\bx|over|across)[^|;]{0,25}$', pre): near[int(k[-1][0] or k[-1][1])].add(int(m[1]))
rows = [(c, y0, y1, t, 2 if n else int(any(y0 - 16 <= y <= y1 + 3 for y in near[c]))) for c, y0, y1, t, n in rows]
T = collections.defaultdict(lambda: [0, 0, []])
for c, y0, y1, t, n in rows: T[t][0] += 1; T[t][1] += n > 0; T[t][2].append(y1 - y0)
if a:
    w = csv.writer(open(a[0], 'w')); w.writerow(['column', 'y0', 'y1', 'type', 'named']); w.writerows((c, y0, y1, t, int(n)) for c, y0, y1, t, n in sorted(rows))
print(len(rows), 'cells,', sum(r[4] == 2 for r in rows), 'named,', sum(r[4] == 1 for r in rows), 'only mentioned,', sum(not r[4] for r in rows), 'not at all,', len(T), 'types')
print('not at all, by height:', dict(sorted(collections.Counter((r[2] - r[1]) // 50 * 50 for r in rows if not r[4]).items())))
for t, (n, k, H) in sorted(T.items(), key=lambda q: q[1][1] - q[1][0]):
    if n > k: print(f'type {t}: {n} copies, {n-k} not named, height {min(H)}-{max(H)}')
print('not named by column:', dict(sorted(collections.Counter(r[0] for r in rows if not r[4]).items())))
