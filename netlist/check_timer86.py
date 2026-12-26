# Compares timer86.v (made by script) with the hand-read ../verilog/gime_timer.v: 1. the twelve stages and the event flip-flop: which wire clocks which, all with the same reset; 2. yosys: load, set, clear, carries, "reached zero", count clock, all inputs. Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/timer86.v').read()
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
st = [l.split()[4:] for l in src.splitlines() if re.match(r'//   SFF \d+ \d+:', l)]; ev = next(l.split()[3:] for l in src.splitlines() if re.match(r'//   \d+ \d+:', l))      # SFF: inverse, Q, set, clear, clock; FF: inverse, Q, clear, D, clock
LAT = 'V7255 V7955 V10319 V7927 H13187 V18456 V18271 V17323 H4965 V10785 V10206 V11652'.split()                  # true outputs of the latches FF95 D0-D7, FF94 D0-D3 (regs86)
G = dict(zip(LAT, (f'n[{i}]' for i in range(12)))) | {s[1]: f'q[{i}]' for i, s in enumerate(st)} | {s[0]: f'~q[{i}]' for i, s in enumerate(st)} | {ev[1]: 'evq', ev[0]: '~evq'} | dict(V10878='wr94', V15637='~reset', V8981='tins', H10756='clk8', H10446='line')
if __name__ == '__main__':
    assert len(st) == 12 and not set(I) - drv - set(G), set(I) - drv - set(G)
    assert all(st[i][4] == st[i - 1][0] for i in range(12) if i & 3), st; assert ev[4] == st[0][4] and ev[2] == 'V15637', ev
    print('ok: three groups of four stages, inside a group each clocked by the inverse output of the one before; the event flip-flop has the clock of bit 0, the chip reset clears it')
    bus = lambda i: '{' + ', '.join('o_' + s[i] for s in st[::-1]) + '}'
    top = f'''module t(input [11:0] n, q, input evq, wr94, reset, tins, clk8, line, output ok);
{"".join(f"  wire {o};" + (f" wire {o[2:]} = {G.get(o[2:], o)};" if o[2:] in I else "") + chr(10) for o in O)}{"".join(f"  wire {i} = {G[i]};{chr(10)}" for i in I if i not in drv)}  timer86 u({", ".join(f".{i}({i})" for i in I + O)});
  wire load, zero, tck; wire [11:0] sn, cn, ck; gime_timer_gates g(o_{st[0][4]}, reset, wr94, evq, n, q, load, zero, sn, cn, ck); gime_timer_clk c(clk8, line, tins, tck);
  assign ok = {bus(2)} == sn & {bus(3)} == cn & {{o_{st[8][4]}, o_{st[4][4]}, o_{st[0][4]}}} == {{ck[8], ck[4], tck}} & o_{ev[3]} == zero; endmodule'''
    def run(j):
        k, text = j; p = f'{here}/.t{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
        try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_timer.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
        finally: os.remove(p)
    def brk(c, r, i, j):                                               # input i of the gate takes input j's wire
        l = next(l for l in src.splitlines() if l.endswith(f'// {c} {r}')); h, t = l.split(' = ', 1); n = re.findall(r'\b[HVW]\d+(?:_\d+)?\b', t); k = 0
        def f(m): nonlocal k; k += 1; return n[j] if k - 1 == i else m[0]
        return src.replace(l, h + ' = ' + re.sub(r'\b[HVW]\d+(?:_\d+)?\b', f, t))
    BAD = [brk(8, 12833, 0, 1), brk(15, 4850, 2, 1), brk(14, 4261, 1, 0), brk(12, 3500, 3, 2), brk(8, 12658, 1, 0), brk(7, 12137, 0, 1), brk(12, 11912, 1, 0), brk(15, 10721, 0, 1), brk(8, 12625, 2, 1)]
    with ThreadPoolExecutor(10) as ex: R = list(ex.map(run, enumerate([src] + BAD)))
    r = R[0]; print('proved: load, set and clear of 12 bits, carries, reached zero, count clock equal' if r.returncode == 0 else r.stdout[-2500:] + r.stderr[-1500:]); bad = r.returncode
    for w in R[1:]: ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
    sys.exit(bool(bad))
