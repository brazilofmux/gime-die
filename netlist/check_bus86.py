# Compares bus86.v (made by script) with the hand-read Verilog: E and Q (../verilog/gime_eq.v), when the chip answers a read and when it takes a byte from RAM (gime_cpurd.v), the read control of the palette
# (gime_arrayrw.v), the test gates of FF91 (gime_devsel.v). 1. flip-flops, latches and the 23 switchable drivers: what feeds, enables and clears each, and on which wire of the data bus; 2. yosys: all gates equal for all inputs.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/bus86.v').read()
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
FF = [l.split()[3:] for l in src.splitlines() if re.match(r'//   \d+ \d+:', l)]; LAT, TRI = ([l.split()[4:] for l in src.splitlines() if re.match(rf'//   {k} \d+ \d+:', l)] for k in ('LAT', 'TRI'))
out = lambda c, r: re.search(rf'assign (o_\S+) = [^;]*;(?: assign o_\S+ = [^;]*;)?  // {c} {r}$', src, re.M)[1]
D = 'V16278 V4700 V19473 V10844 V8570 V20876 V20806 V19843'.split()                                                     # inner data bus D0-D7 (the same metal feeds the registers, check_joined86.py)
IQ, FQ = 'H5024 H4780_3 WI2 H16477_2 V8614 V10143'.split(), 'H16422 V14726 V14315 H18166 V12667 V12640'.split()         # the flags of FF92 and FF93, bits 0-5 (irq86.cells)
RAMD = [l[5] for l in LAT]
if __name__ == '__main__':
    (qi, q, qc, qd, qck), (ei, e, ec, ed, eck), (fi, f, fc, fd, fck) = FF
    assert ed == q and qc == ec == fc and qd == out(2, 12358)[2:] and qck == out(2, 12602)[2:] and eck == out(0, 12641)[2:]
    pi, pt = re.search(r'assign o_(\S+) = [^;]*; assign o_(\S+) = [^;]*;  // 5 16292', src).groups(); ramen = out(4, 16050)[2:]
    assert len(LAT) == 8 and len({l[2] for l in LAT}) == 1 and all(l[3:5] == [pt, pi] for l in LAT) and len(set(RAMD)) == 8
    want = [[D[b], ramen, LAT[b][0]] for b in range(8)] + [[D[b], 'V5201', IQ[b]] for b in range(6)] + [[D[b], 'V13519', FQ[b]] for b in range(6)] + [[D[b], out(13, 9712)[2:], s] for b, s in ((0, 'V17081'), (1, 'H10635'), (5, 'V16989'))]
    assert TRI == want, [(a, b) for a, b in zip(TRI, want) if a != b]
    print('ok: E takes Q, Q and E on their own clocks; eight latches for the byte from RAM, one clock pair, one clear; 23 switchable drivers: RAM byte on D0-D7, FF92 and FF93 on D0-D5, font dots 0, 1 and 5')
    G = dict(V22502='fast', V23392='~fast', H12394='h0', V22673='n1', V24621='t', H14941='~t', V21590='~f1', V23692='f1', V24590='q', V25095='e', H14978='~f2', H14036='a[0]', V5478='a[5]', V7925='a[6]', V6360='a[7]', V7680='(&a[15:8])',
             V7225='~(&a[15:9] & ~a[8])', H17455='~ram', V9621='rw', Wrwn2='~rw', H9783_2='d1', H9782='d2', H11148='test', V12720='pal_n')
    miss = set(I) - drv - set(G); assert not miss, miss
    eq = open(here + '/../verilog/gime_eq.v').read(); ref = ''.join(re.search(rf'^ *wire {n} *= .*?;', eq, re.M)[0].replace(f'wire {n} ', f'wire r_{n} ') + '\n' for n in ('qg', 'qck', 'eg', 'eck', 'd')); ref = re.sub(r'\b(qg|eg)\b(?=[ |)])', r'r_\1', ref).replace('r_r_', 'r_')
    top = f'''module t(input [15:0] a, input fast, h0, n1, t, f1, f2, q, e, ram, rw, d1, d2, test, output ok);
  wire pal_n = ~(a[15:4] == 12'hFFB & e);                          // its gate is in rgb86
{"".join(f"  wire {o};" + (f" wire {o[2:]} = {G.get(o[2:], o)};" if o[2:] in I else "") + chr(10) for o in O)}{"".join(f"  wire {i} = {G[i]};{chr(10)}" for i in I if i not in drv)}  bus86 u({", ".join(f".{i}({i})" for i in I + O)});
{ref}  wire q1, q2, drive, open, prd; gime_ff91test ft(test, d1, d2, q1, q2); gime_cpurd cr(a, ram, rw, d1, d2, drive); gime_ramtake tk(f1, f2, t, n1, a[0], open);
  gime_arrayrw ar(.a(a), .e(e), .rw(rw), .e2(rw & d2), .pal_rd(prd), .pal_wr(), .mmu_rd(), .mmu_wr());
  assign ok = {out(2, 12358)} == r_d & {out(2, 12602)} == r_qck & {out(0, 12641)} == r_eck & {out(0, 11138)} == e & {out(0, 10961)} == q & {out(0, 10299)} == ~e & {out(0, 10577)} == ~q & {out(0, 12817)} == ~(e | q)
    & {out(10, 3852)} == drive & {out(13, 9712)} == (rw & d1) & {out(13, 10377)} == (rw & d2) & {out(13, 11110)} == ~test & {out(11, 9576)} == prd & {out(4, 15563)} == open & o_{pt} == open & o_{pi} == ~open & {out(4, 16050)} == ram; endmodule'''
    def run(j):
        k, text = j; p = f'{here}/.b{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
        try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_cpurd.v ../verilog/gime_arrayrw.v ../verilog/gime_devsel.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
        finally: os.remove(p)
    def brk(c, r, i, j):                                               # input i of the gate takes input j's wire
        l = next(l for l in src.splitlines() if l.endswith(f'// {c} {r}')); h, t = l.split(' = ', 1); W = r'\b[HVW]\w+\b'; n = re.findall(W, t); k = 0
        def g(m): nonlocal k; k += 1; return n[j] if k - 1 == i else m[0]
        return src.replace(l, h + ' = ' + re.sub(W, g, t))
    BAD = [brk(2, 12358, 1, 2), brk(1, 12079, 0, 1), brk(2, 12602, 0, 1), brk(2, 14731, 1, 0), brk(0, 12641, 0, 1), brk(0, 12817, 0, 1), brk(14, 15425, 3, 2), brk(16, 15393, 0, 1), brk(13, 17488, 2, 1), brk(13, 9712, 0, 1), brk(13, 10377, 1, 0),
           brk(13, 10413, 1, 0), brk(11, 7726, 0, 1), brk(11, 9334, 1, 0), brk(11, 9576, 1, 0), brk(1, 13935, 0, 1), brk(1, 13935, 2, 0), brk(3, 13856, 2, 1), brk(1, 13828, 1, 0)]
    with ThreadPoolExecutor(10) as ex: R = list(ex.map(run, enumerate([src] + BAD)))
    r = R[0]; print('proved: clocks and data of E and Q, the ways to their pins, NOT (E or Q), when the data pins are driven, the moment of the RAM byte, read control of the palette, test gates: equal for all inputs' if r.returncode == 0 else r.stdout[-2500:] + r.stderr[-1500:]); bad = r.returncode
    for w in R[1:]: ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
    sys.exit(bool(bad))
