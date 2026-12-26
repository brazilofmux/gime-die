# Compares rest86.v (made by script) with what the cells are read to be: the input buffers of the pins, the clocks of the test mode, three inverters, and a flip-flop that nothing reads.
# There is no hand-read Verilog for these; the joined run (check_joined86.py) uses all of them but the flip-flop. Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/rest86.v').read()
ff = [l.split()[3:] for l in src.splitlines() if re.match(r'//   \d+ \d+:', l)]; assert ff == ['Wdead Wdeadn Wclr Winv Wload'.split()], ff
body = src[src.index('module'):]; assert 'Wdead' not in body
print('ok: one flip-flop, both its outputs unused')
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
G = dict(Pck='ck', Ptest='test', Prw='rw', Prst='rst', Wa5='a5', Wa7='a7', Wb7='b7', Wd3='d3', Wt='t') | {f'Pr{i}': f'r[{i}]' for i in range(8)}
free = set(I) - drv - set(G); assert not free, free
top = f'''module t(input ck, test, rw, rst, a5, a7, b7, d3, t, input [7:0] r, output ok);
  wire {", ".join("n_" + o[2:] for o in O)};
  rest86 u({", ".join(f".{i}({G.get(i) or 'n_' + i})" for i in I)}, {", ".join(f".{o}(n_{o[2:]})" for o in O)});
  assign ok = {{n_Wck, n_Wtest, n_Wrw, n_Wrst}} == {{ck, test, rw, rst}} & {{{", ".join(f"n_Wr{i}" for i in range(7, -1, -1))}}} == r        // the buffers do not turn over
    & n_Wtestp == (t & d3) & n_Wtestl == (t & ~d3)        // test mode, t = crystal/8: D3 of the data bus says which counter gets the fast clock
    & n_Wna7 == ~a7 & n_Wna5 == ~a5 & n_Wnb7 == ~b7; endmodule'''
def run(j):
    k, text = j; p = f'{here}/.r{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
    try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)}; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
    finally: os.remove(p)
BAD = (('~|{Wd3, Wnt}', '~|{Wnd3, Wnt}'), ('o_Wrst = Prst', 'o_Wrst = ~Prst'), ('o_Wr2 = Pr2', 'o_Wr2 = Pr3'), ('o_Wna5 = ~Wa5', 'o_Wna5 = ~Wa7'))
for x, y in BAD: assert x in src, x
with ThreadPoolExecutor(5) as ex: R = list(ex.map(run, enumerate([src] + [src.replace(x, y, 1) for x, y in BAD])))
r = R[0]; print('proved: 12 input buffers, both test clocks and three inverters' if r.returncode == 0 else r.stdout[-2500:] + r.stderr[-1500:]); bad = r.returncode
for w in R[1:]: ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
sys.exit(bool(bad))
