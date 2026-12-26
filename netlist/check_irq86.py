# Compares irq86.v (made by script) with the hand-read ../verilog/gime_irq.v (event gates, sums), gime_regsel.v (gime_irqsel, the read selects) and gime87_irqclr.v (the clear after a read, both chips): 1. flip-flops: what clocks, clears and feeds each; 2. yosys: all gates, all inputs. Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/irq86.v').read()
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
FF = [l.split()[3:] for l in src.splitlines() if re.match(r'//   \d+ \d+:', l)]; DF = [l.split()[4:] for l in src.splitlines() if re.match(r'//   DFF \d+ \d+:', l)]      # FF: inverse, Q, clear, D, clock; DFF: inverse, Q, D, clock
FL, (R2, R3) = FF[:12], FF[12:]; TIE = {'V5625', 'W10205', 'V14790', 'V13131', 'H17169', 'H4219_2'}                                                              # supply taps, seen on the photo
EN = 'H5687 V7437 H3938 H16384 V10670 H15580_2 H15931 V12207 V14602 H17715 W12759 H17956_2'.split()                                                            # FF92 D0-D5, FF93 D0-D5 (regs86)
PAD = 'V8809 H3103 W3098'.split()                                                                                                                             # IL0, IL1, IL2
out = lambda c, r: re.search(rf'assign (\S+) = .*// {c} {r}$', src, re.M)[1]
G = dict(zip(EN, [f'en[{i}]' for i in range(12)])) | dict(zip(PAD, [f'il[{i}]' for i in range(3)])) | {f[1]: f'f[{i}]' for i, f in enumerate(FL)} | {R2[1]: 's2', R2[0]: '~s2', R3[1]: 's3', R3[0]: '~s3', DF[0][1]: 'h1', DF[0][0]: '~h1', DF[1][1]: 'h2', DF[1][0]: '~h2'} \
  | dict(V13681='vb', V10994='idle', V12175='tim', V9154='ien', H7579='fen', V15637='rst_n', V5183='a[4]', V7807='~a[5]', V6765='~a[6]', V6360='a[7]', V7680='(&a[15:8])', V8785='~a[3]', H12325='~a[2]', V5411='a[1]', H11940_3='~a[0]', V5381='a[0]', V6242='rw', H11416_3='~e', V11453='dot', H15346='f2') | {t: "1'b1" for t in TIE}
if __name__ == '__main__':
    assert len(FL) == 12 and not set(I) - drv - set(G), set(I) - drv - set(G)
    assert all(f[3] in TIE for f in FL); assert len({f[2] for f in FL[:6]}) == len({f[2] for f in FL[6:]}) == 1 and FL[0][2] != FL[6][2]
    assert R2[2] == R3[2] == 'V15637' and R2[4] == R3[4] == 'H15346'; assert DF[1][2] == DF[0][1] and DF[0][3] == DF[1][3] == 'V11453' and DF[0][2] == 'V10994'
    print('ok: twelve flags, data tied high, one clear for the six of FF92 and one for the six of FF93; the clear circuits on crystal/2 and the chip reset; horizontal border = picture latch idle, two flip-flops on the dot clock')
    bus = lambda i, L: '{' + ', '.join('o_' + s[i] for s in L[::-1]) + '}'
    top = f'''module t(input [15:0] a, input [11:0] en, f, input [2:0] il, input vb, idle, tim, ien, fen, rst_n, rw, e, s2, s3, h1, h2, dot, f2, output ok);
{"".join(f"  wire {o};" + (f" wire {o[2:]} = {G.get(o[2:], o)};" if o[2:] in I else "") + chr(10) for o in O)}{"".join(f"  wire {i} = {G[i]};{chr(10)}" for i in I if i not in drv)}  irq86 u({", ".join(f".{i}({i})" for i in I + O)});
  wire [5:0] c2, c3; wire n2, n3, r2, r3; gime_irq_gates g({{tim, h2, vb, ~il}}, en[5:0], en[11:6], ien, fen, f[5:0], f[11:6], c2, c3, n2, n3); gime_irqsel s(a, e, rw, r2, r3);
  wire clr2 = ~(~(r2 | ~s2) | ~rst_n), clr3 = ~(~(r3 | ~s3) | ~rst_n);                       // as in gime87_irqclr.v
  assign ok = {bus(4, FL)} == {{c3, c2}} & {out(14, 3177)} == ~n2 & {out(14, 3387)} == ~n3 & {{o_{R3[3]}, o_{R2[3]}}} == {{r3, r2}} & o_{FL[0][2]} == clr2 & o_{FL[6][2]} == clr3; endmodule'''
    def run(j):
        k, text = j; p = f'{here}/.i{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top)
        try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} ../verilog/gime_irq.v ../verilog/gime_regsel.v; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
        finally: os.remove(p)
    def brk(c, r, i, j):                                               # input i of the gate takes input j's wire
        l = next(l for l in src.splitlines() if l.endswith(f'// {c} {r}')); h, t = l.split(' = ', 1); n = re.findall(r'\b[HVW]\d+(?:_\d+)?\b', t); k = 0
        def f(m): nonlocal k; k += 1; return n[j] if k - 1 == i else m[0]
        return src.replace(l, h + ' = ' + re.sub(r'\b[HVW]\d+(?:_\d+)?\b', f, t))
    BAD = [brk(18, 5581, 1, 0), brk(11, 18376, 0, 1), brk(17, 4850, 2, 1), brk(10, 15270, 0, 1), brk(14, 3911, 0, 1), brk(17, 11798, 4, 3), brk(17, 11274, 0, 1), brk(17, 11344, 1, 0), brk(9, 14713, 1, 0), brk(10, 13455, 0, 1)]
    with ThreadPoolExecutor(11) as ex: R = list(ex.map(run, enumerate([src] + BAD)))
    r = R[0]; print('proved: twelve event gates, both sums to the pins, read selects of FF92 and FF93, both clears equal' if r.returncode == 0 else r.stdout[-2500:] + r.stderr[-1500:]); bad = r.returncode
    for w in R[1:]: ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else 'NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
    sys.exit(bool(bad))
