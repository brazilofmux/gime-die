# Compares font86.v (made by script) with the hand-read ../verilog/gime_oldfont.v, gime_textshift.v, gime_textpixel.v, gime_blink.v, gime_gfx.v and gime_bytesel of gime_fetch.v.
# 1. storage: clocks, clears and data of seven text flip-flops, eight graphics flip-flops and the two of the blink; 2. yosys: all gates, all inputs. Broken copies must fail.
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); src = open(here + '/font86.v').read()
I, O = (x.split(', ') for x in re.search(r'\(input (.*?), output (.*?)\)', src).groups()); drv = {o[2:] for o in O}
R = {(int(m[1]), int(m[2])): m[3].split() for m in re.finditer(r'^//   RFF (\d+) (\d+): (.*)$', src, re.M)}; T = {(int(m[1]), int(m[2])): m[3].split() for m in re.finditer(r'^//   TFF (\d+) (\d+): (.*)$', src, re.M)}      # RFF inverse, Q, clear, first half open, second half open, D; TFF inverse, Q, clear, clock
TEXT = [R[k] for k in ((8, 9796), (8, 10703), (7, 9727), (7, 9100), (7, 11997), (8, 11367), (7, 10950))]; GFX = [R[k] for k in ((11, 12055), (11, 9717), (11, 10277), (11, 11007), (10, 9230), (10, 9788), (10, 9823), (9, 11221))]
FIRST = 'H18464_2 V22318 H18317 H16329 H17234 H18280 H16819_2 H16780'.split(); THIRD = 'V20254 V21616 Wt2 V22558 H17862_2 Wt5 V18701 H16676'.split()          # the two registers behind the RAM pins, bit 0-7
DOTS = 'H10041 V19364 V19836 V19770 V19518'.split(); TIE = 'V16344'; BLINK = T[5, 13818][0]                                                                  # dots of the font ROM, p[0] = the right one; the wire tied to ground; blink phase
G = dict(H16084='coco3', V15877='~coco3', V16480='ag', V17062='~ag', V18477='~s5', H20757='~s6', V19369='gm[0]', V18571='~gm[0]', H21679='~gm[1]', H21324='r5', V18755='r6', V13804='dot', V20591='rst_n', V16314='row3', V16043='tb', V19498='load', V16344="1'b0",
         V22346='~a7', Wa7='a7', H16366_2='a6', Wunder='under', V22551='attr', V20395='~attr', H12104='tev', V14286='gfx', V21316='hres[1]', V23413='hres[2]', V22535='~n1', V12749='cres1') | {n: f'f[{i}]' for i, n in enumerate(FIRST)} | {n: f'th[{i}]' for i, n in enumerate(THIRD)} | {n: f'p[{i}]' for i, n in enumerate(DOTS)}
if __name__ == '__main__':
    G |= {q[1]: f's[{i}]' for i, q in enumerate(TEXT)} | {q[1]: f'q[{i}]' for i, q in enumerate(GFX)} | {BLINK: 'blink'}; clk = {x: 0 for q in TEXT + GFX for x in q[2:5]}
    drive = lambda c, r: re.search(rf'assign o_(\S+) = .*// {c} {r}$', src, re.M)[1]; two = lambda c, r: re.search(rf'assign o_(\S+) = ~V13804; assign o_(\S+) = V13804;  // {c} {r}', src).groups()
    assert len(R) == 15 and all(tuple(q[2:5]) == (drive(8, 11820),) + two(8, 12030) for q in TEXT) and all(tuple(q[2:5]) == (drive(8, 12309),) + two(10, 8637) for q in GFX)
    a, b = T[5, 13050], T[5, 13818]; assert len(T) == 2 and a[2] == b[2] == 'V20591' and a[3] == 'H12104' and b[3] == a[0]
    print('ok: seven text and eight graphics flip-flops, all change when the dot clock rises, one clear each; blink = two halvings of the timer event, cleared by the chip reset')
    free = set(I) - drv - set(G) - {q[k] for q in list(R.values()) + list(T.values()) for k in (0, 1)} - set(clk); assert not free, free
    vec = lambda n, L: ''.join(f"{'o_' + x if 'o_' + x in O else x}, " for x in reversed(L))[:-2]
    top = f'''module t(input coco3, ag, s5, s6, r5, r6, dot, rst_n, row3, tb, load, a6, a7, under, attr, tev, gfx, n1, cres1, blink, input [1:0] gm, input [2:1] hres, input [7:0] f, th, q, input [4:0] p, input [6:0] s, output ok);
{"".join(f"  wire {o};" + (f" wire {o[2:]} = {o};" if o[2:] in I and o[2:] not in G else "") + chr(10) for o in O)}{"".join(f"  wire {i} = {G.get(i, 0)};{chr(10)}" for i in I if i not in drv or i in G)}  font86 u({", ".join(f".{i}({i})" for i in I + O)});
  wire f6, f5, inv, clr, fg, sel; wire [6:0] d; wire [7:0] gd, nx;
  gime_oldfont a(.coco3(coco3), .ag(ag), .gm(gm), .s({{th[6], s5}}), .r({{r6, r5}}), .font6(f6), .font5(f5), .invert(inv)); gime_textshift b(load | tb, p, s, d);
  gime_textpixel c(row3, rst_n, s[6], under, a6, a7, attr, blink, clr, fg); gime_bytesel e(n1, hres, gfx, f, th, sel, gd); gime_gfxnext g(q, gd, cres1, attr, ~load, 1'b0, nx);
  assign ok = th[6] != s6 || {{o_{drive(6, 14793)}, o_{drive(7, 17686)}, o_{drive(5, 21391)}, o_{drive(8, 11820)}, o_{drive(4, 17063)}, o_{drive(3, 17205)}, o_{drive(8, 12309)}, {vec('d', [q[5] for q in TEXT])}, {vec('q', [q[5] for q in GFX])}}} == {{f6, f5, inv, clr, fg, sel, gfx & rst_n, d, nx}}; endmodule'''
    def run(j):
        k, text = j; p = f'{here}/.o{os.getpid()}_{k}.v'; open(p, 'w').write(text + '\n' + top); V = ' '.join(f'../verilog/gime_{n}.v' for n in 'oldfont textshift textpixel fetch gfx'.split())
        try: return subprocess.run([os.environ.get('YOSYS', 'yosys'), '-q', '-p', f'read_verilog {os.path.basename(p)} {V}; hierarchy -check -top t; proc; flatten; opt; sat -verify -prove ok 1 t'], cwd=here, capture_output=True, text=True)
        finally: os.remove(p)
    def brk(c, r, i, w):                                               # input i of the gate takes wire w
        l = next(l for l in src.splitlines() if l.endswith(f'// {c} {r}')); h, t = l.split(' = ', 1); k = 0
        def f(m): nonlocal k; k += 1; return w if k - 1 == i else m[0]
        return src.replace(l, h + ' = ' + re.sub(r'\b(?:[HV]\d+(?:_\d+)?|W\w+)\b', f, t))
    BAD = [brk(8, 17927, 1, 'V16480'), brk(6, 20894, 2, 'V18571'), brk(5, 21358, 1, 'H21679'), brk(6, 21208, 0, 'H21324'), brk(5, 21566, 3, 'H21279'), brk(8, 11820, 0, 'V16344'), brk(8, 12134, 0, 'V16344'), brk(6, 10359, 2, 'V19836'), brk(3, 16890, 0, 'Wa7'),
           brk(4, 15877, 2, 'Wa7'), brk(4, 16293, 0, 'Wa7'), brk(4, 17133, 1, 'V22551'), brk(3, 17205, 3, 'V13804'), brk(7, 17093, 1, 'V18701'), brk(11, 8948, 0, 'V16344'), brk(11, 8808, 1, 'V12749'), brk(10, 10695, 1, 'V13241'), brk(9, 12373, 1, 'V13801'),
           brk(9, 13806, 4, 'V14321'), brk(10, 11882, 5, 'V18454'), brk(8, 12309, 0, 'V16344')]
    assert all(x != src for x in BAD)
    with ThreadPoolExecutor(9) as ex: Z = list(ex.map(run, enumerate([src] + BAD)))
    r = Z[0]; print('proved: font address, inverse letters, text shift register, underline and blink, byte switch, graphics shift register, both clears: equal for all inputs' if r.returncode == 0 else r.stdout[-2500:] + r.stderr[-1500:]); bad = r.returncode
    for i, w in enumerate(Z[1:]): ok = w.returncode and 'proof did fail' in (w.stdout + w.stderr).lower(); print('broken copy', 'fails, as it should' if ok else f'{i} NOT CAUGHT: ' + w.stderr[-300:]); bad |= not ok
    sys.exit(bool(bad))
