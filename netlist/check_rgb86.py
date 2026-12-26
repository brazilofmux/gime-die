# Compares rgb86.v (made by script) with the hand-read ../verilog/gime_border.v (CoCo 1/2 colours, FF9A, blanking, inside the picture), and with the palette's address, write gate and picture / border switches as in gime86_top.v and gime_arrayrw.v: 1. flip-flops: phases, clear, data; 2. yosys: all gates, all inputs. Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/rgb86.v').read()
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
FF = [l.split()[4:] for l in src.splitlines() if re.match(r'//   RFF \d+ \d+:', l)]                    # inverse, Q, clear, first half open, second half open, D; bits 0-5
out = lambda c, r: re.search(rf'assign (\S+) = .*// {c} {r}$', src, re.M)[1]
MEM = 'V15407 H6301 H7663 H9022 H8465 H7276_2'.split()                                                 # the palette memory's outputs, bits 0-5 (NOTES.md, "THE MEMORY MAPPER'S OUTPUTS" and "PALETTE TO THE RGB PINS")
COL = 'H14758 H17196 H18663 V18384'.split()                                                            # colour number, inverse outputs of its four flip-flops
FF9A = 'V12085 V12025 H13972 V12112 V12785 V12146'.split()                                             # inverse outputs of the latches
G = dict(zip(COL, [f'n[{i}]' for i in range(4)])) | dict(zip(FF9A, [f'~ff9a[{i}]' for i in range(6)])) | {f[1]: f'q[{i}]' for i, f in enumerate(FF)} | {m: f'mem[{i}]' for i, m in enumerate(MEM)} \
  | dict(H11461='pal', V17125='a[0]', H17301='a[1]', H18768='a[2]', H19114='a[3]', V15452='pal', V11225='e', V11065='rw', V13804='dot', V15637='rst_n', V13668='rst_n', V9589='~css', H7473='~gm2', V9767='~ag', V9081='~gm1', V8634='ag', V11514='~coco', V11310='hb', V12695='vb', V11530='vbo', V11469='hbo')
W = [('W12251', 3, 12251), ('', 5, 15631), ('', 5, 14270), ('', 5, 15387), ('', 10, 8043), ('', 4, 14553)]    # drivers of B low, G low, R low, B high, G high, R high
if __name__ == '__main__':
    assert len(FF) == 6 and not set(I) - drv - set(G), set(I) - drv - set(G)
    ph = re.search(r'assign o_(\S+) = ~V13804; assign o_(\S+) = V13804;  // 10 7624', src).groups()       # the dot clock's two phases
    assert all((f[3], f[4]) == ph for f in FF) and {f[2] for f in FF} <= {'V15637', 'V13668'} and [f[5] for f in FF] == MEM
    print('ok: six flip-flops between palette memory and switches, first half open while the dot clock is low, second while it is high; all cleared by the chip reset')
    bus = lambda L: '{' + ', '.join(L[::-1]) + '}'
    top = f'''module t(input [15:0] x, input [3:0] n, a, input [5:0] ff9a, q, mem, input pal, e, rw, dot, rst_n, css, gm2, ag, gm1, coco, hb, vb, vbo, hbo, output ok);
{"".join(f"  wire {o};" + (f" wire {o[2:]} = {G.get(o[2:], o)};" if o[2:] in I else "") + chr(10) for o in O)}{"".join(f"  wire {i} = {G[i]};{chr(10)}" for i in I if i not in drv)}  rgb86 u({", ".join(f".{i}({i})" for i in I + O)});
  wire [5:0] c; wire inside, blank; gime_border b(ff9a, coco, ag, gm2, gm1, css, hb, vb, hbo, vbo, c, inside, blank);
  assign ok = {bus([out(c, r) for _, c, r in W])} == ~(inside ? q : c) & {bus([out(8, 15243), out(8, 17160), out(7, 18627), out(7, 19011)])} == (pal ? a : n) & {out(11, 8599)} == (pal & e & ~rw) & {out(11, 7412)} == blank; endmodule'''
    def run(j):
        k, text = j; p = f'{here}/.g{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
        try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_border.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
        finally: os.remove(p)
    def brk(c, r, i, j):                                               # input i of the gate takes input j's wire
        l = next(l for l in src.splitlines() if l.endswith(f'// {c} {r}')); h, t = l.split(' = ', 1); n = re.findall(r'\b[HVW]\d+(?:_\d+)?\b', t); k = 0
        def f(m): nonlocal k; k += 1; return n[j] if k - 1 == i else m[0]
        return src.replace(l, h + ' = ' + re.sub(r'\b[HVW]\d+(?:_\d+)?\b', f, t))
    BAD = [brk(8, 15243, 1, 2), brk(11, 8599, 0, 1), brk(14, 4434, 1, 0), brk(14, 5693, 2, 1), brk(14, 4644, 1, 0), brk(8, 19636, 1, 0), brk(12, 3291, 1, 2), brk(11, 5702, 2, 1), brk(10, 6228, 2, 1), brk(12, 9224, 0, 1), brk(10, 6508, 1, 2), brk(12, 9015, 2, 1)]
    with ThreadPoolExecutor(13) as ex: R = list(ex.map(run, enumerate([src] + BAD)))
    r = R[0]; print('proved: palette address and write gate, border colour in all modes, blanking, picture / border switches to the six pad drivers equal' if r.returncode == 0 else r.stdout[-2500:] + r.stderr[-1500:]); bad = r.returncode
    for w in R[1:]: ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
    sys.exit(bool(bad))
