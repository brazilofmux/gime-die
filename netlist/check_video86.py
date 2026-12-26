# Compares video86.v (made by script) with the hand-read ../verilog/gime_composite.v, gime_hline.v (gime_syncout) and gime_burst's use.
# 1. the delay line: eight latches one behind the other, open on alternate halves of the crystal clock, never cleared; 2. yosys: all gates, all inputs. Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/video86.v').read()
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
L = [m[3].split() for m in re.finditer(r'^//   LAT (\d+) (\d+): (.*)$', src, re.M)]; TIE = 'Wtie'                    # Q, inverse, clear, two phases, D
IN = dict(V14590='pal[0]', V14784='pal[1]', V14331='pal[2]', V13844='pal[3]', H8176='pal[4]', V10229='pal[5]', V10316='mono', H6014='bpi', V9931='win', H7481='blank', V19349='vs')
if __name__ == '__main__':
    PA, PB = L[0][4], L[0][3]                                          # PB = NOT PA
    assert len(L) == 8 and L[0][5] == 'V12662' and all(L[i][5] == L[i - 1][0] for i in range(1, 8)) and all(q[2] == TIE and tuple(q[3:5]) == ((PB, PA) if i % 2 == 0 else (PA, PB)) for i, q in enumerate(L))
    print('ok: eight latches in a row behind crystal / 8, open on alternate halves of the crystal clock, clear tied off')
    buf = re.search(r'assign o_(\S+) = ~(\S+); assign o_(\S+) = (\S+);  // 11 6610', src).groups(); assert buf == (PA, buf[1], PB, buf[1]), buf      # the first latch is open while the crystal clock is high
    G = dict(IN) | {buf[1]: "1'b0"}; r = re.search(r'assign o_(\S+) = (\S+) \^ (\S+);  // 8 14998', src); HS = next(x[:-1] if x[-1] == ';' else x for x in r.groups()[1:] if x != 'V19349'); G[HS] = 'hs'
    for i, q in enumerate(L): G[q[0]] = f'line[{i}]'; G[q[1]] = f'~line[{i}]'
    out = lambda c, r: 'o_' + re.search(rf'assign o_(\S+) = .*// {c} {r}$', src, re.M)[1]; free = set(I) - drv - set(G); assert not free, free
    top = f'''module t(input [7:0] line, input [5:0] pal, input mono, bpi, win, blank, hs, vs, output ok);
{"".join(f"  wire {o};" + (f" wire {o[2:]} = {o};" if o[2:] in I and o[2:] not in G else "") + chr(10) for o in O)}{"".join(f"  wire {i} = {G[i]};{chr(10)}" for i in G if i in I)}  video86 u({", ".join(f".{i}({i})" for i in I)}, {", ".join(f".{o}({o})" for o in O)});
  wire a, b, c, cs, hn, vn, pt, pc, pb; gime_syncout s(.hs(hs), .vs(vs), .hsync_n(hn), .vsync_n(vn), .csync(cs)); gime_composite_drv d(a, b, c, pt, pc, pb);
  gime_composite_gates g(.line(line), .pal(pal), .mono(mono), .bpi(bpi), .burst_win(win), .blank(blank), .csync(cs), .a(a), .b(b), .c(c));
  assign ok = {{{out(8, 19286)}, {out(0, 15300)}, {out(5, 14027)}, {out(7, 20893)}, {out(5, 16536)}}} == {{pt, pc, pb, ~hn, ~vn}};
endmodule'''
    def run(j):
        k, text = j; p = f'{here}/.v{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
        try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_composite.v ../verilog/gime_hline.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
        finally: os.remove(p)
    def brk(c, r, i, w):                                               # input i of the gate takes wire w
        l = next(l for l in src.splitlines() if l.endswith(f'// {c} {r}')); h, t = l.split(' = ', 1); k = 0
        def f(m): nonlocal k; k += 1; return w if k - 1 == i else m[0]
        return src.replace(l, h + ' = ' + re.sub(r'\b(?:[HV]\d+(?:_\d+)?|W\w+)\b', f, t))
    BAD = [brk(10, 4448, 4, L[2][0]), brk(9, 6369, 0, L[4][0]), brk(10, 4240, 4, L[5][0]), brk(9, 7906, 3, 'V14719'), brk(11, 4551, 4, 'V13813'), brk(9, 5010, 0, 'V15415'), brk(11, 5284, 0, 'V12729'), brk(10, 7693, 5, 'V10229'), brk(11, 7656, 2, 'V9931'),
           brk(12, 5838, 0, L[4][0]), brk(12, 5838, 1, 'V10316'), brk(13, 11006, 0, 'V9931'), brk(8, 14998, 1, 'H7481'), brk(11, 8180, 0, 'V16071'), brk(12, 7374, 1, 'V12462'), brk(12, 8421, 2, 'H7685'), brk(12, 8176, 0, 'H8176'), brk(12, 7549, 6, 'V10938'),
           brk(14, 8871, 0, 'V9617'), brk(14, 7824, 2, 'H8176'), brk(13, 8596, 1, 'H8490'), brk(0, 15300, 0, 'V15750'), brk(7, 20893, 0, 'V19349')]
    assert all(x != src for x in BAD)
    with ThreadPoolExecutor(9) as ex: Z = list(ex.map(run, enumerate([src] + BAD)))
    r = Z[0]; print('proved: fifteen hue gates, burst, mono, composite sync, the three level wires and their drivers, HSYNC and VSYNC drivers: equal for all inputs' if r.returncode == 0 else r.stdout[-2500:] + r.stderr[-1500:]); bad = bool(r.returncode)
    for i, w in enumerate(Z[1:]): ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else f'{i} NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
    sys.exit(bool(bad))
