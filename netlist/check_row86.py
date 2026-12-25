# Compares row86.v (made by script) with the hand-read ../verilog/gime_rowdecode.v, gime_rowcount.v and gime_lines.v.
# 1. flip-flops: four toggling stages in a chain, each with its own set and clear; the step flip-flop; sync through two flip-flops on one clock. 2. yosys: all gates, all inputs. Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/row86.v').read()
L = [l.split()[1:] for l in src.splitlines() if re.match(r'//   (\w+ )?\d+ \d+:', l)]; st = [l[3:] for l in L if l[0] == 'SFF']; dff = [l[3:] for l in L if l[0] == 'DFF']; step, = [l[2:] for l in L if l[0] == '16']
assert len(st) == 4 and st[0][4] == 'V5345' and all(b[4] == a[0] for a, b in zip(st, st[1:])), st
assert step[1:] == ['V6463', 'H9706', 'V7433', 'V7307'] and dff[0][2] == 'V9596' and dff[1][2] == dff[0][1] and dff[1][3] == dff[0][3] and dff[1][1] == 'V9888', (step, dff)
print('ok: four stages in a chain; row end -> step flip-flop, clocked by the picture start; sync -> two flip-flops on one clock')
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
G = {q: f'row[{i}]' for i, (_, q, *_r) in enumerate(st)} | {s[0]: f'~row[{i}]' for i, s in enumerate(st)} | dict(V6463='step', V11530='vborder', V9021='rst_n', V6725='coco3', V7569='ag', V7894='~ag', V7860='v[0]', V9112='v[1]', V7339='v[2]',
     V7250='lpr[0]', H5061='lpr[1]', H5549_2='lpr[2]', V4479='f[0]', V4186='f[1]', V4730='f[2]', V3811='f[3]', V9888='sync', H10510='test', H10718='other')
assert not set(I) - drv - set(G), set(I) - drv - set(G)
used = [o for o in O]; un = lambda t: ''.join(f'  wire {o}; wire {o[2:]} = {G.get(o[2:], o)};\n' for o in used)
extra = ''.join(f'  wire {i} = {G[i]};\n' for i in I if i not in drv)
top = f'''module t(input [3:0] row, f, input [2:0] v, lpr, input step, vborder, rst_n, coco3, ag, sync, test, other, output ok);
{un(0)}{extra}  row86 u({", ".join(f".{i}({i})" for i in I + O)});
  wire [2:0] code; wire e, c11, ul, load, clear; gime_lines m(coco3, ag, v, lpr, code); gime_rowdecode d(code, row, e, c11, ul); gime_rowload r(~coco3, step, vborder, rst_n, load, clear);
  wire [3:0] set_n = {{{", ".join("o_" + s[2] for s in st[::-1])}}}, clr_n = {{{", ".join("o_" + s[3] for s in st[::-1])}}};
  assign ok = o_V7569 == ag & {{o_V6266, o_V6817, o_H7402}} == code & o_V7433 == e & o_H8625 == c11 & o_H9325 == ul & o_V4669 == load & o_V4796 == clear & o_H9706 == ~(o_V5497 | ~rst_n) & o_V5345 == ~o_V5497 & o_V5497 == (test ? sync : other)
    & set_n == ~({{4{{load}}}} & f) & clr_n == ~(({{4{{load}}}} & ~f) | {{4{{clear}}}}); endmodule'''
def run(j):
    k, text = j; p = f'{here}/.r{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
    try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_rowdecode.v ../verilog/gime_rowcount.v ../verilog/gime_lines.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
    finally: os.remove(p)
BAD = (('~&{V6353, H7402, V6817, H8064}', '~&{V6353, H7402, H8064}'), ('~&{H9666, H9740}', '~&{H9740}'), ('V4796 | (H8482', 'V4796 | (V4730'), ('~&{V7311, V7569, H6634, H6181}', '~&{V7311, V7569, H6634}'))
for x, y in BAD: assert x in src, x
with ThreadPoolExecutor(5) as ex: R = list(ex.map(run, enumerate([src] + [src.replace(x, y, 1) for x, y in BAD])))
r = R[0]; print('proved: lines-per-row code, end of row, underline row, load, clear and the preset gates equal' if r.returncode == 0 else r.stdout[-2500:] + r.stderr[-1500:]); bad = r.returncode
for w in R[1:]: ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
sys.exit(bool(bad))
