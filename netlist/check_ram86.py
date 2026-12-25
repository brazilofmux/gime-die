# Compares ram86.v (made by script) with the hand-read ../verilog/gime_zmux.v and gime_ramctl.v (RAS, CAS, write enables, row or column): yosys, all inputs. The CAS loop is cut at its held value: the next value must be equal always, CAS and the write enables whenever the loop has settled. Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/ram86.v').read()
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
PAD = 'V5481 V4192_2 H3520 H3309 H21424 V4183 V4450 V4675 H21677_2 H21261 H20424 H20390 H17700_2 V15004_2 V15379 H21692_2'.split()       # pins A0-A15
BUF = 'V5381 V5411 V6842 V6874 V5183 V5478 V7925 V6360 V9182 V8811 V8840 V8867 V9056 V14220 V14408 V14919'.split()                      # behind their buffers
VID = 'V5268 V6123 V6794 H16503 V6677 H21470 H18915_2 V10257 V8393 H17415 V8778 V7803 H16367_3 V7891 H18950_3 H19619_3 H21273_3 H21238'.split()   # A1-A18
MAP = 'H16052_2 H20628 V6209 V8416 V8927 H20844'.split()                                                                                 # A13-A18 behind the mapper
Z = 'H8232 V3701 W8746 H15526 H16116 H19747 H19573 H20621 H20776'.split()
G = {n: f'a[{i}]' for i, n in enumerate(PAD)} | {n: f'vid[{i + 1}]' for i, n in enumerate(VID)} | {n: f'map[{i + 13}]' for i, n in enumerate(MAP)}
G |= dict(V7507='s2', W19715='~ram', V24682='~h0', H14384_2='fast', V22673='n1', V21354='~n1', V23210='t1', V23244='l1', V23752_2='t2', V21919='rst_n', V24166='rw', V23576='sel', V23325='l2', H12813='hold')
assert not set(I) - drv - set(G), set(I) - drv - set(G)
bus = lambda n: '{' + ', '.join(n[::-1]) + '}'
top = f'''module t(input [15:0] a, input [18:1] vid, input [18:13] map, input s2, ram, h0, fast, n1, t1, l1, t2, l2, rst_n, rw, sel, hold, output ok);
{"".join(f"  wire o_{n};" + (f" wire {n} = {G.get(n, 'o_' + n)};" if n in I else "") + chr(10) for n in sorted(drv))}{"".join(f"  wire {n} = {G[n]};{chr(10)}" for n in I if n not in drv)}  ram86 u({", ".join(f".{n}({n})" for n in I + O)});
  wire uu, hn, ras_n, cas_n, wea_n, web_n, s1; wire [8:0] z;
  gime_ramctl r(n1, t1, l1, t2, ram, h0, fast, rst_n, hold, rw, sel, uu, hn, ras_n, cas_n, wea_n, web_n); gime_colsel c(n1, uu, l2, s1); gime_zmux m(s1, s2, {{map, a[12:1]}}, vid, z);
  assign ok = ~{bus(['o_' + n for n in Z])} == z & o_H12813 == hn & ~o_V25127 == ras_n & (hn != hold | {{~o_W9845, ~o_H11065, ~o_H11310}} == {{cas_n, wea_n, web_n}}) & {bus(['o_' + n for n in BUF])} == a; endmodule'''
def run(j):
    k, text = j; p = f'{here}/.z{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
    try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_zmux.v ../verilog/gime_ramctl.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
    finally: os.remove(p)
BAD = (('? V8416 : V9182', '? V9182 : V8416'), ('? V7803 : H16503', '? H16503 : V7803'), ('(V22673 | V21530)', '(V21530 | V21530)'), ('~&{V22708, V23325}', '~&{V23325, V23325}'), ('~&{V23667, H11974}', '~&{V23667, V23576}'), ('| V24166 |', '|'), ('~&{V21919, V23244, H12813}', '~&{V21919, H12813}'), ('o_H20776 = ~', 'o_H20776 = '), ('o_W9845 = ~', 'o_W9845 = '))
for x, y in BAD: assert src.count(x) == 1, x
if __name__ == '__main__':
    with ThreadPoolExecutor(9) as ex: R = list(ex.map(run, enumerate([src] + [src.replace(x, y) for x, y in BAD])))
    r = R[0]; print('proved: the nine address pins, RAS, CAS, both write enables, row or column, and the sixteen address buffers equal' if r.returncode == 0 else r.stdout[-2500:] + r.stderr[-1500:]); bad = r.returncode
    for w in R[1:]: ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
    sys.exit(bool(bad))
