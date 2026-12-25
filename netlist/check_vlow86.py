# Compares vlow86.v (made by script) with the hand-read ../verilog/gime_vaddr.v (load gates), gime_vrow.v (row step and its clocks), gime_vsel.v (row length) and gime_refresh.v (gime_xclk).
# 1. flip-flops: seven toggling stages in a chain (FF9F), six side by side, each with its own clock gate (A3-A8). 2. yosys: all gates, all inputs. Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/vlow86.v').read()
st = [l.split()[4:] for l in src.splitlines() if re.match(r'//   SFF \d+ \d+:', l)]; X, A = st[:7], st[7:]; assert len(A) == 6      # inverse, Q, set, clear, clock
assert all(b[4] == a[0] for a, b in zip(X, X[1:])), X; assert len({a[4] for a in A}) == 6
print('ok: FF9F: seven stages in a chain, each clocked by the inverse output of the one before; A3-A8: six stages with six clocks')
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
G = {q: f'a[{i+3}]' for i, (_, q, *_r) in enumerate(A)} | {s[0]: f'~a[{i+3}]' for i, s in enumerate(A)} | dict(zip(('V5631', 'V5659', 'H18176', 'H6244', 'V5715', 'H6804', 'V5260'), (f'~d[{i}]' for i in range(7)))) \
  | dict(zip(('H16679_3', 'H18948', 'H18001_2', 'W6383', 'V5319', 'H6734', 'H7017'), (f'd[{i}]' for i in range(7)))) | dict(zip(('V5487', 'W15733', 'V5697', 'V4713', 'V5527_2', 'V5437'), (f'~e[{i}]' for i in range(6)))) \
  | dict(V6206='reset', V4362='loadx', W4492='loada', V21815='vis', V22673='div[3]', V22645='div[4]', V22732_2='div[5]', V23238='~div[6]', V6463='step', V5300='hven', V4286='x5', V23501='gfx', V24243='~hres[2]', V23413='hres[2]',
         V23530='~hres[1]', V24574='~attr', V24458='attr', V23629='~gfx', V24638='~gfx')
assert not set(I) - drv - set(G), set(I) - drv - set(G)
bus = lambda k, i, n: '{' + ', '.join('o_' + s[i] for s in n[::-1]) + '}'
top = f'''module t(input [8:3] a, input [6:0] d, input [5:0] e, input [6:3] div, input [2:1] hres, input reset, loadx, loada, vis, step, hven, x5, gfx, attr, output ok);
{"".join(f"  wire {o};" + (f" wire {o[2:]} = {G.get(o[2:], o)};" if o[2:] in I else "") + chr(10) for o in O)}{"".join(f"  wire {i} = {G[i]};{chr(10)}" for i in I if i not in drv)}  vlow86 u({", ".join(f".{i}({i})" for i in I + O)});
  wire [6:0] cx, sx, ca, sa; gime_vaddr_load l0(reset, loadx, d, cx, sx); gime_vaddr_load l1(reset, loada, {{1'b0, e}}, ca, sa);
  wire m16, m32, m64, m128, xck; wire [8:3] tt, ck; gime_vsel v(hres, attr, gfx, ~gfx, m16, m32, m64, m128); gime_vrow w(a, m16, m32, m64, m128, x5, hven, tt); gime_vrow_clocks c(tt, hven, ~step, ck);
  wire p = ~o_V16535, q = ~o_V16568; gime_xclk k(vis, p, q, {{div, 3'b0}}, xck);
  assign ok = {{{bus(0, 3, X)}, {bus(0, 2, X)}}} == {{cx, sx}} & {{{bus(0, 3, A)}, {bus(0, 2, A)}}} == {{ca[5:0], sa[5:0]}} & {bus(0, 4, A)} == ck & o_{X[0][4]} == xck; endmodule'''
def run(j):
    k, text = j; p = f'{here}/.v{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
    try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_vaddr.v ../verilog/gime_vrow.v ../verilog/gime_vsel.v ../verilog/gime_vsum.v ../verilog/gime_refresh.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
    finally: os.remove(p)
BAD = []
for row, cut in (('19 12177', 3), ('19 11094', 2), ('19 16744', 1), ('17 13049', 0), ('2 16612', -1), ('8 21064', 1)):          # one input of the gate takes another's place
    l = next(l for l in src.splitlines() if l.endswith('// ' + row)); n = re.findall(r'\b[HVW]\d+(?:_\d+)?\b', l.split('=')[1]); i = cut % len(n); h, t = l.split('='); BAD.append(src.replace(l, h + '=' + re.sub(rf'\b{n[i]}\b', n[i - 1], t)))
with ThreadPoolExecutor(6) as ex: R = list(ex.map(run, enumerate([src] + BAD)))
r = R[0]; print('proved: load gates of 13 stages, row step A3-A8 with its clocks, row length, clock of the FF9F counter equal' if r.returncode == 0 else r.stdout[-3500:] + r.stderr[-1500:]); bad = r.returncode
for w in R[1:]: ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
sys.exit(bool(bad))
