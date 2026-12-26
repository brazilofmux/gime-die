# Compares vcount86.v (made by script) with the hand-read ../verilog/gime_vcount.v.
# 1. flip-flops: nine toggling stages in a chain, one clear; the end-of-frame flip-flop; clocks and clear. 2. yosys: all three latches, over every line, setting and state.
# The decoder dec8 is one cell whose inside is not followed: here it does what gime_vcount.v says (which setting is which output is taken from there). Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/vcount86.v').read()
ff = [l.split()[3:] for l in src.splitlines() if re.match(r'//   \d+ \d+:', l)]; st, end = ff[:9], ff[9]; assert len(ff) == 10
for i, (inv, q, clr, d, ck) in enumerate(st): assert d == inv and clr == 'V19430' and ck == (st[i - 1][0] if i else 'H11127'), (i, st[i])
assert end[0] == 'V19276' and end[2:] == ['V18674', 'H10954', 'H11196']
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
for l in ('o_H11127 = ~V17515;', 'o_H11196 = ~V17515;', 'o_V19430 = &{V19276, V18674};'): assert l in src, l
assert not {'H13299', 'H13861'} & set(I)
print('ok: nine stages in a chain, one clear = NOT end-of-frame flip-flop AND reset, both clocked by NOT strobe; decoder outputs 010 and 110 have no user')
G = {q: f'line[{i}]' for i, (_, q, *_r) in enumerate(st)} | {f[0]: f'~line[{i}]' for i, f in enumerate(st)} | dict(V20948='h50', V20404='lpf[1]', H14768='lpf[0]', V17515='g', V18816='rst', V18674="1'b1", V19276="1'b1")
LAT = dict(H8961='wide', V18177='border', V19349='vsync'); FB = dict(H9000='wide', H9384='border', H10531='vsync')            # out, and the other half
free = set(I) - drv - set(G); assert not free, free
def inst(k):
    c = []
    for i in I:
        if i in G: v = G[i]
        elif i in LAT or i in FB: v = f's{k-1}_{i}' if k else ('' if i in LAT else '~') + (LAT.get(i) or FB[i]) + '_p'
        else: v = f's{k}_{i}'
        c.append(f'.{i}({v})')
    return f'  wire {", ".join(f"s{k}_{o[2:]}" for o in O)};\n  vcount86 u{k}({", ".join(c)}, {", ".join(f".{o}(s{k}_{o[2:]})" for o in O)});\n'
N = 4
top = f'''module dec8(input h, a, b, output n0, n1, n2, n3, n4, n5, n6, n7); assign n0 = ~(~h & ~a & ~b);
  assign n1 = ~(~h & ~a & b), n2 = ~(~h & a & ~b), n3 = ~(~h & a & b), n4 = ~(h & ~a & ~b), n5 = ~(h & ~a & b), n6 = ~(h & a & ~b), n7 = ~(h & a & b); endmodule
module t(input [8:0] line, input h50, input [1:0] lpf, input rst, g, wide_p, border_p, vsync_p, output ok);
{"".join(inst(k) for k in range(N))}  wire last_n, first, fin, b, v, w; wire [7:0] sel_n;
  gime_vcount m(line, h50, lpf, last_n, first, fin, sel_n); gime_vlatches l(line, h50, lpf, rst, g, border_p, vsync_p, wide_p, b, v, w);
  wire still = {" & ".join(f"s{N-1}_{n} == s{N-2}_{n}" for n in list(LAT) + list(FB))};
  assign ok = s0_W10885 == first & s0_V21535 == fin & s0_H10954 == ~last_n & ((rst & g) | (still & s{N-1}_H8961 == w & s{N-1}_V18177 == b & s{N-1}_V19349 == v)); endmodule'''
def run(j):
    k, text = j; p = f'{here}/.v{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
    try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_vcount.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
    finally: os.remove(p)
BAD = (('~|{V21891, H10360}', '~|{V20950, H10360}'), ('{V19834, V19817, V21803}', '{V20948, V19817, V21803}'), ('(V17515 & W9589)', '(W9589)'), ('~&{V22384, W11552', '~&{V22384, W12042'))
for x, y in BAD: assert x in src, x
with ThreadPoolExecutor(5) as ex: R = list(ex.map(run, enumerate([src] + [src.replace(x, y, 1) for x, y in BAD])))
r = R[0]; print('proved: first line, end line, end of frame and all three latches equal' if r.returncode == 0 else r.stdout[-2500:] + r.stderr[-1500:]); bad = r.returncode
for w in R[1:]: ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
sys.exit(bool(bad))
