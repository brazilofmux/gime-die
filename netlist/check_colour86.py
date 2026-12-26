# Compares colour86.v (made by script) with the hand-read gates in ../verilog: gime_textcolor.v, gime_oldtext.v, gime_oldsemi.v, gime_oldgfx.v, gime_gfx.v (gime_gfxcolor), gime_semihalf.v. 1. flip-flops: phases, clear, data; 2. yosys: the data of the four flip-flops and the "lower half" latch, all inputs. Broken copies must fail.
# One condition: CoCo 1/2 with A/G off is text, never "not text" (so in gime_mode.v). The four semigraphics gates of bit 0 have the text wire as an extra input, which then changes nothing.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/colour86.v').read()
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O} - {'V16181'}; G0 = dict(V16181='lower')   # the latch "lower half" is cut open: its old value is an input
FF = [l.split()[4:] for l in src.splitlines() if re.match(r'//   RFF \d+ \d+:', l)]                    # inverse, Q, clear, first half open, second half open, D; bits 0-3
G = G0 | dict(V21551='coco3', V17062='~ag', V16000='r[7]', V22551='attr_en', V18357='~right', V18571='~gm0', V20422='fg', H20769_3='inv', V20371='text', V14286='gfx', V9589='~css', H9132='(lpr == 6)', V23376='cres1', H15735_2='~r[3]', H18137='~r[2]', V14856_2='~r[1]', V17005='~r[0]', V18616='dot', V18674='rst_n') \
  | {w: f'a[{i}]' for i, w in enumerate('H18393 H21192 H19510 V22340 V23285 V21905'.split())} | {w: f'r[{i}]' for i, w in enumerate('V16058 V17213 H18207 V17500 V17386 H21558 H19149'.split())} | {w: f'q[{i}]' for i, w in enumerate('V19594 V18324 V16387 V16512'.split())} \
  | {w: f'row[{i}]' for i, w in enumerate('V6665 H8554_2 H8958 H8980'.split())}
if __name__ == '__main__':
    assert len(FF) == 4 and not set(I) - drv - set(G), set(I) - drv - set(G)
    ph = re.search(r'assign o_(\S+) = ~V18616; assign o_(\S+) = V18616;  // 6 14968', src).groups()       # the dot clock's two phases
    assert all((f[3], f[4], f[2]) == ph + ('V18674',) for f in FF)
    print('ok: four flip-flops for the colour number, first half open while the dot clock is low, second while it is high; all cleared by one reset')
    top = f'''module t(input [7:0] r, input [5:0] a, input [3:0] q, input [3:0] row, input [2:0] lpr, input coco3, ag, attr_en, lower, right, gm0, fg, inv, text, gfx, css, cres1, dot, rst_n, output ok);
{"".join(f"  wire {o};" + (f" wire {o[2:]} = {o};" if o[2:] in I and o[2:] in drv else "") + chr(10) for o in O)}{"".join(f"  wire {i} = {G[i]};{chr(10)}" for i in I if i not in drv)}  colour86 u({", ".join(f".{i}({i})" for i in I + O)});
  wire half; gime_semihalf sh(lpr, row, lower, half);
  wire g0, g2, g3; wire [1:0] g1; gime_gfxcolor gc(q, gfx, coco3, cres1, attr_en, g0, g1, g2, g3);
  wire [3:0] l, b, c, d; wire [3:1] og; gime_oldtext ot(coco3, text, attr_en, ag, css, r[7], fg ^ inv, l); gime_oldsemi os(coco3, ag, r, lower, right, b); gime_oldgfx o2(coco3, gfx, gm0, css, q[1], og);
  gime_textcolor tc(fg, inv, coco3, text, attr_en, a, r[7], ~ag, ~coco3, g0, g1, g2, {{3'b111, g3}}, l | b | {{og, 1'b0}}, c, d);
  assign ok = {{{", ".join("o_" + f[5] for f in FF[::-1])}}} == d & o_V16181 == half | ~coco3 & ~ag & ~text; endmodule'''
    def run(j):
        k, text = j; p = f'{here}/.c{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
        v = ' '.join(f'../verilog/gime_{x}.v' for x in 'textcolor oldtext oldsemi oldgfx gfx semihalf'.split())
        try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} {v}; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
        finally: os.remove(p)
    def brk(c, r, i, w):                                               # input i of the gate takes wire w
        l = next(l for l in src.splitlines() if l.endswith(f'// {c} {r}')); h, t = l.split(' = ', 1); k = 0
        def f(m): nonlocal k; k += 1; return w if k - 1 == i else m[0]
        return src.replace(l, h + ' = ' + re.sub(r'\b(?:[HV]\d+(?:_\d+)?|W\w+)\b', f, t))
    BAD = [brk(4, 20836, 1, 'V18357'), brk(4, 18249, 3, 'H21192'), brk(3, 20102, 4, 'H19510'), brk(8, 15940, 2, 'V21634'), brk(8, 16393, 4, 'V16181'), brk(9, 20299, 2, 'V17213'), brk(8, 17125, 5, 'V14856_2'), brk(7, 21032, 0, 'H19149'), brk(9, 18624, 0, 'V19369'), brk(7, 20405, 0, 'V17062'),
           brk(8, 16707, 3, 'V16387'), brk(5, 18701, 0, 'V18324'), brk(7, 16256, 0, 'V22551'), brk(5, 17620, 1, 'V22339'), brk(9, 18763, 2, 'V14533'), brk(2, 20033, 3, 'V22729'), brk(8, 8853, 1, 'H8554_2'), brk(8, 9237, 2, 'H8980')]
    assert all(b != src for b in BAD)
    with ThreadPoolExecutor(9) as ex: R = list(ex.map(run, enumerate([src] + BAD)))
    r = R[0]; print('proved: colour number of a dot equal in every mode: CoCo 3 text, attributes and graphics, CoCo 1/2 letters, semigraphics and graphics' if r.returncode == 0 else r.stdout[-2500:] + r.stderr[-1500:]); bad = r.returncode
    for w in R[1:]: ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
    sys.exit(bool(bad))
