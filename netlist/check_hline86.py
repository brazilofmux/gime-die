# Compares hline86.v (made by script) with the hand-read ../verilog/gime_hcount.v and gime_hline.v, gate by gate, and joins it to hcount86.
# 1. flip-flops and the counter's clear; 2. every wire the two blocks share is the same metal; 3. yosys proves every gate for all inputs. Broken copies must fail.
import contextlib, io, os, re, runpy, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/hline86.v').read()
ff = {l.split()[1]: l.split()[3:] for l in src.splitlines() if re.match(r'//   \d+ \d+:', l)}; a, b, e = ff['18'], ff['17'], ff['3']   # inverse Q clear D clock
RST, CK = 'V22837', 'V7507'
assert a[2:] == [RST, 'V5324', CK] and b[2:] == [RST, a[1], CK] and b[0] == 'V5362' and e[2:] == [RST, 'V21762', CK] and e[0] == 'H14485', ff
print('ok: start -> two flip-flops in a row -> picture latch; end of line -> one flip-flop; all three on one clock and one reset')
def nets(block):
    old, sys.argv = sys.argv, ['x', f'{here}/{block}.cells', f'{here}/{block}_wires.csv']
    with contextlib.redirect_stdout(io.StringIO()): m = runpy.run_path(here + '/../tools/extract86.py')
    sys.argv = old; g = {}
    for n, v in m['SEG'].items(): g.setdefault(m['fd'](n), set()).update(tuple(s) for s in v if s[2] - s[1] > 40)
    return lambda n: g[m['fd'](n)]
A, B = nets('hcount86'), nets('hline86')
LINK = dict(clock=('V7507', CK), clear=('V4160', 'H13404'), x5=('V6821', 'V8451b'), idle=('H17275_2',) * 2, blank=('V6186',) * 2, start=('V5324',) * 2, end=('V5628',) * 2, b_start=('V5205',) * 2,
            b_end=('V6758',) * 2, eol=('H18320', 'V17536'), eight=('V9150',) * 2, open=('H16713',) * 2, close=('H16717',) * 2)
for k, (p, q) in LINK.items(): assert A(p) & B(q), k
for k, (p, q) in LINK.items():
    for l, (r, t) in LINK.items(): assert k == l or not (A(p) & B(t)), (k, l)
print('ok:', len(LINK), 'wires shared with hcount86, each the same metal in both, none mixed up')
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups())
want = dict(o_V5572='q', o_H17275_2='qn', o_V6517='vis', o_V6186='hb', o_V9596='sync', o_H17068_2='so', o_H16648='shut', o_V9931='win', o_V8451b='~H18329', o_H13404='V22837 & H14485', o_V21762='~V17536', o_V7507='V22535')
assert set(O) == set(want), set(O) ^ set(want)
top = f'''module t(input {", ".join(I)}, output ok); wire q, qn, vis, hb, sync, so, shut, win; wire {", ".join(O)};
  hline86 a({", ".join(f".{i}({i})" for i in I + O)});
  gime_hlatch p({CK}, ~V5362, ~V5628, {RST}, V5572, H17275_2, q, qn); gime_hlatch w({CK}, ~V5205, ~V6758, {RST}, V6517, V6186, vis, hb);
  gime_hsync s({CK}, V17536, V9150, {RST}, V9596, H17068_2, sync, so); gime_burst u({CK}, H16713, H16717, {RST}, H16648, V9931, shut, win);
  assign ok = {" & ".join(f"({k} == ({v}))" for k, v in want.items())}; endmodule'''
def run(text):
    p = f'{here}/.l{os.getpid()}.v'; open(p, 'w').write(text + '\n' + top)
    try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_hcount.v ../verilog/gime_hline.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
    finally: os.remove(p)
r = run(src); print('proved: all gates equal' if r.returncode == 0 else r.stdout[-2000:] + r.stderr[-2000:]); bad = r.returncode
for x, y in (('V22837 & V6517', 'V6517'), ('(V7507 | V9150)', '(V9150)'), ('= ~V17536', '= V17536')):
    assert x in src; w = run(src.replace(x, y, 1)); ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
sys.exit(bool(bad))
