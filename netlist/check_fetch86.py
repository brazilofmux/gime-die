# Compares fetch86.v (made by script) with the hand-read ../verilog/gime_fetch.v (gime_fetch, gime_fetch2), gime_load.v, gime_semiside.v and with the strobe and p of gime86_top.v.
# 1. storage: clocks, clear and data of 32 latches and the half-character flip-flop; 2. yosys: all gates, all inputs. Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/fetch86.v').read()
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
LAT = [l.split()[4:] for l in src.splitlines() if re.match(r'//   LAT \d+ \d+:', l)]; FF = [l.split()[3:] for l in src.splitlines() if re.match(r'//   \d+ \d+:', l)]      # Q, inverse, clear, open while high, its inverse, D
FIRST, THIRD, ATTR, CHAR = (LAT[i:i + 8] for i in (0, 8, 16, 24))         # each bit 0-7
RAMD = [q[5] for q in FIRST + THIRD]                                      # the data pins D0-D7, as they reach the two registers (NOTES.md, "110 of 134 latches labelled")
OUTQ = {'a': [q[0] for q in ATTR], 'r': [q[0] for q in CHAR], 'rn': [q[1] for q in CHAR], 't': [q[0] for q in THIRD], 'tn': [q[1] for q in THIRD], 'f': [q[0] for q in FIRST]}
G = dict(V24682='~c32', V22645='c32', V22490='c64', V23568='~c64', V23204='c128', V23231='~c128', V23665='n1', V21354='~n1', V22535='~n1', V23210='t1', V23752_2='t2', V24124='t3', V24219='t4', H13444='~l2', V23325='l2', H13928='~l1', V18616='dot', V22583='pulse_n',
         V24243='~hres[2]', V23413='hres[2]', V23530='~hres[1]', V23713='hres[1]', V23501='gfx', V21666='txt', V24574='~attr', V22551='attr', V20591='rst_n') | {FF[0][1]: 'z'}
if __name__ == '__main__':
    assert len(LAT) == 32 and len(FF) == 1 and not (set(I) - drv - set(G) - set(RAMD) - {q for l in LAT for q in l[:2]})
    ck = lambda r, L: all((q[3], q[4], q[2]) == r + ('V20591',) for q in L); two = lambda c, a, b, x: re.search(rf'assign o_(\S+) = ~{x}; assign o_(\S+) = {x};  // {c} {a}', src).groups()
    drive = lambda c, r: re.search(rf'assign o_(\S+) = .*// {c} {r}$', src, re.M)[1]
    k1, k3, kn = drive(1, 16859), drive(0, 16092), drive(6, 14062)
    assert ck(two(2, 18255, 0, k1), FIRST) and ck(two(4, 19962, 0, k3), THIRD) and ck(two(4, 17936, 0, kn), ATTR) and ck(two(6, 17653, 0, kn), CHAR)
    assert [q[5] for q in ATTR] == OUTQ['f'] and [q[5] for q in CHAR] == OUTQ['t'] and len(set(RAMD)) == 16 and FF[0][2] == 'V20591'
    print('ok: 32 latches in four registers, one clock and one clear each; the second stage takes bit by bit what the first and third register hold')
    top = f'''module t(input c32, c64, c128, n1, t1, t2, t3, t4, l1, l2, dot, pulse_n, gfx, txt, attr, z, rst_n, input [2:1] hres, output ok);
{"".join(f"  wire {o};" + (f" wire {o[2:]} = {o};" if o[2:] in I else "") + chr(10) for o in O)}{"".join(f"  wire {i} = {G.get(i, 0)};{chr(10)}" for i in I if i not in drv)}  fetch86 u({", ".join(f".{i}({i})" for i in I + O)});
  wire s1, s3, s1b, s3b, load, zc, zn, left; gime_fetch fa(c32, c64, c128, hres, attr, gfx, txt, s1, s3); gime_fetch2 fb(c32, c64, c128, hres, attr, gfx, txt, s1b, s3b);
  gime_load ld(pulse_n, n1, c32, c64, hres, gfx, txt, load); gime_semiside ss(pulse_n, l2, c32, txt, hres[2], z, zc, zn, left);
  wire strobe = n1 & t1 & t2 & t3 & t4, p = t1 & ~l2 & ~n1;
  assign ok = {{o_{FIRST[0][3]}, o_{THIRD[0][3]}, o_{ATTR[0][3]}, o_{CHAR[0][3]}, o_{FF[0][4]}, o_{FF[0][3]}, o_{drive(3, 19928)}}} == {{strobe & s1 | p & s1b, strobe & s3 | p & s3b, {{2{{load & dot & ~l1}}}}, zc, zn, left}}; endmodule'''
    def run(j):
        k, text = j; p = f'{here}/.f{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
        try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_fetch.v ../verilog/gime_load.v ../verilog/gime_semiside.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
        finally: os.remove(p)
    def brk(c, r, i, w):                                               # input i of the gate takes wire w
        l = next(l for l in src.splitlines() if l.endswith(f'// {c} {r}')); h, t = l.split(' = ', 1); k = 0
        def f(m): nonlocal k; k += 1; return w if k - 1 == i else m[0]
        return src.replace(l, h + ' = ' + re.sub(r'\b(?:[HV]\d+(?:_\d+)?|W\w+)\b', f, t))
    BAD = [brk(0, 16580, 1, 'V23231'), brk(0, 17664, 2, 'V24574'), brk(3, 17031, 1, 'V24243'), brk(1, 16334, 3, 'V22490'), brk(2, 17240, 0, 'V23204'), brk(1, 15577, 0, 'V21354'), brk(2, 13301, 2, 'V23325'), brk(0, 16336, 1, 'V23210'),
           brk(2, 17837, 5, 'V23568'), brk(1, 17838, 0, 'V24682'), brk(3, 18147, 1, 'V23325'), brk(6, 14062, 1, 'V23325'), brk(2, 16822, 1, 'H13928'), brk(3, 19928, 0, 'V23413')]
    assert all(b != src for b in BAD)
    with ThreadPoolExecutor(9) as ex: R = list(ex.map(run, enumerate([src] + BAD)))
    r = R[0]; print('proved: opening of both registers for both bytes of a slot, load pulse, second stage clock, left / right half: equal in every mode' if r.returncode == 0 else r.stdout[-2500:] + r.stderr[-1500:]); bad = r.returncode
    for w in R[1:]: ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
    sys.exit(bool(bad))
