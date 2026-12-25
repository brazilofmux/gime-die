# The blocks of the 1986 netlist as ONE circuit: clock86 (divider, ring, resets, strobe), hcount86, hline86, vcount86, row86 (row counter, row step), dot86 (mode gates, dot clock), vlow86 and vhigh86 (video address: row start A3-A18, FF9F counter, adder, refresh). Run from power-on, half a crystal clock at a time.
# Outside wires: only the crystal, RESET, TEST, register bits (their latches are not in the netlist yet).
# 1. every wire named in two blocks is the same metal, and no two different ones are; 2. simulation of 64 cases at once: all 16 settings x 4 random power-on states and moments of RESET, each with another text or graphics mode;
# 3. compared with what the chip's owners measured and what the hand-read model says. Broken copies must fail. The cell behaviours (flip-flops, ring latches, dec8) are those in NOTES.md.
# usage: check_joined86.py [show]
import contextlib, io, os, random, runpy, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); BL = ('clock86', 'hcount86', 'hline86', 'vcount86', 'row86', 'dot86', 'vlow86', 'vhigh86'); M = {}; show = sys.argv[1:] == ['show']
for b in BL:
    old, sys.argv = sys.argv, ['x', f'{here}/{b}.cells', f'{here}/{"chip86" if b in ("dot86", "vlow86", "vhigh86") else b}_wires.csv']
    with contextlib.redirect_stdout(io.StringIO()): M[b] = runpy.run_path(here + '/../tools/extract86.py')
    sys.argv = old
key = lambda b, n: (b, M[b]['fd'](n)); seg = {}
for b in BL:
    for n, v in M[b]['SEG'].items(): seg.setdefault(key(b, n), set()).update(tuple(s) for s in v if s[2] - s[1] > 40)
LINK = '''clock86 V22535 hline86 V22535 | clock86 V22837 hline86 V22837 | clock86 H14485_2 hline86 H14485 | clock86 V5324 hcount86 V5324 | clock86 V17515 vcount86 V17515 | clock86 V18674 vcount86 V18674
 clock86 V18816 vcount86 V18816 | hcount86 V7507 hline86 V7507 | hcount86 V4160 hline86 H13404 | hcount86 V6821 hline86 V8451b | hcount86 H17275_2 hline86 H17275_2 | hcount86 V6186 hline86 V6186
 hcount86 V5324 hline86 V5324 | hcount86 V5628 hline86 V5628 | hcount86 V5205 hline86 V5205 | hcount86 V6758 hline86 V6758 | hcount86 H18320 hline86 V17536 | hcount86 V9150 hline86 V9150
 hcount86 H16713 hline86 H16713 | hcount86 H16717 hline86 H16717
 clock86 V7307 row86 V7307 | hline86 V9596 row86 V9596 | vcount86 V18177 row86 V11530 | clock86 V15637 row86 V9021
 clock86 V23452 dot86 V23452 | clock86 V23692 dot86 V23692 | clock86 V24621 dot86 V24621 | clock86 V22535 dot86 V22535 | row86 V6725 dot86 V9206 | row86 V7569 dot86 V7569 | row86 V7311 dot86 V7311 | row86 V7464 dot86 V7464 | row86 V7860 dot86 V7860
 dot86 V11453 row86 V11453
 dot86 V6725 vhigh86 V11514 | dot86 V23413 vlow86 V23413 | dot86 V23530 vlow86 V23530 | dot86 V24638 vlow86 V24638 | dot86 V24638 vlow86 V23629 | dot86 V23501 vlow86 V23501 | dot86 V24243 vlow86 V24243 | dot86 V23740 vlow86 V24574 | dot86 V22551 vlow86 V24458
 clock86 V22645 vlow86 V22645 | clock86 V23238 vlow86 V23238 | clock86 V22732 vlow86 V22732_2 | clock86 V6323 vlow86 V4362 | row86 V6463 vlow86 V6463 | row86 V11530 vhigh86 V13681 | hline86 V6517 vhigh86 V6517
 vlow86 V5504 vhigh86 V5504 | vlow86 V4400 vhigh86 V4400 | vlow86 V4761 vhigh86 V5423'''.replace('\n', '|')
# followed by eye, NOTES.md has the way of each: crystal/16; blanking; x5; border (the load); reset (two branches); scan line b0-b3; counter bits 3, 5, 6; row start A4-A8
EYE = '''clock86 V23665 vlow86 V22673 | hline86 V6517 vlow86 V21815 | hline86 V8451b vlow86 V4286 | row86 V11530 vlow86 W4492 | clock86 V18816 vlow86 V6206 | clock86 V18816 vhigh86 V14442
 vcount86 V20409 vhigh86 H15651 | vcount86 V19662 vhigh86 H13542_2 | vcount86 V19817 vhigh86 V11374 | vcount86 V19879 vhigh86 V12002
 vlow86 H7327 vhigh86 V10021 | vlow86 H7746_2 vhigh86 V10904 | vlow86 H7992_2 vhigh86 W9980
 vlow86 V4374 vhigh86 H15162 | vlow86 V4335 vhigh86 H3280_2 | vlow86 V4494 vhigh86 H12926 | vlow86 V4792 vhigh86 H12874 | vlow86 H12458 vhigh86 V10238'''.replace('\n', '|')
# V18177 = V11530 (border) by eye: row 20438 runs unbroken over column 7 from via (18172,20441) to via (17240,20438); each block's photos show one half of it
par = {}
def root(k):
    while par.get(k, k) != k: k = par[k]
    return k
for l in (LINK + '|' + EYE).split('|'):
    a, x, b, y = l.split(); p, q = key(a, x), key(b, y); assert seg.get(p, set()) & seg.get(q, set()) or l in EYE or (x, y) == ('V18177', 'V11530'), ('no common metal', l); par[root(p)] = root(q)
pins = {key(b, n) for b in BL for k, c, r, P in M[b]['P'] for n, v in P}
mix = [(p, q, sorted(seg[p] & seg[q])) for p in pins for q in pins if p[0] < q[0] and root(p) != root(q) and seg.get(p, set()) & seg.get(q, set())]; assert not mix, ('same metal, not joined', mix)
cells = [(k, b, c, r[0], [root(key(b, n)) for n, v in P]) for b in BL for k, c, r, P in M[b]['P']]
NO = M['clock86']['NO']; drv = [p for k, b, c, r, P in cells for p in (P[i] for i in NO(k))]; assert len(drv) == len(set(drv)), 'two drivers'
at = lambda b, n: root(key(b, n))
IN = {at('clock86', 'V22383'): 'ck', at('clock86', 'V20591'): 'rst', at('clock86', 'H9765'): 'test', at('clock86', 'V6496'): 'test', at('clock86', 'H10233'): '0', at('hline86', 'H18329'): 'narrow',
      at('vcount86', 'V20948'): 'h50', at('vcount86', 'V20404'): 'lpf1', at('vcount86', 'H14768'): 'lpf0', at('row86', 'H10510'): 'test', at('row86', 'H10718'): '0'}
REG = dict(coco3='V6725', nag='V7894', v0='V7860', v1='V9112', v2='V7339', lpr0='V7250', lpr1='H5061', lpr2='H5549_2', f0='V4479', f1='V4186', f2='V4730', f3='V3811'); IN |= {at('row86', n): k for k, n in REG.items()}
DOT = dict(hr2='V23413', hr1='H12124', cr1='V13197', ncr0='H12686_2', nbp='V9950', dag='V8634', dnag='V9767', ngm2='V7888', ngm1='V9081', ngm0='H10374_3', nv0='V7885', coco='H11456'); IN |= {at('dot86', n): k for k, n in DOT.items()}
MODE = [dict(coco3=1, ag=0, v=0, lpr=c, f=f) for f in (0, 3, 15, 9) for c in range(8)] + [dict(coco3=0, ag=0, v=0, lpr=5, f=f) for f in (15, 0, 5, 12, 8, 11, 10, 3)] + [dict(coco3=0, ag=1, v=v, lpr=2, f=f) for f in (15, 0, 6) for v in range(8)]
def more(i, m):                                                        # FF99, FF98 bit 7 and the FF22 copy: every documented graphics mode, text of 32/40 and 64/80 columns with and without attributes, the CoCo 1/2 modes; px = dots per line as documented (1024 and 1280 are not: dots = 0, not judged)
    if m['coco3']:
        bp = i < 24; hr, cr = (i & 7, i >> 3) if bp else ((i & 1) << 2 | i & 2, i >> 2 & 1); px = (128, 160, 256, 320, 512, 640, 1024, 1280)[hr] >> cr if bp else 512 if hr & 4 else 256; gm = i * 5 & 7
    else:                                                              # FF99 bits 0, 1, 3 must not count here: they get any value
        bp, cr, hr = i & 1, i & 3, i >> 1 & 2; v0 = m['v'] & 1; gm = ((2, 4, 6, 7), (0, 1, 3, 5))[v0][i >> 1 & 3]; px = 256 if not m['ag'] or gm == 7 else 64 if gm == 0 else 128
    return m | dict(dots=0 if px > 640 else 912 if px >= 512 else 456 if px >= 256 else 228 if px >= 128 else 114, nag=1 - m['ag'], hr2=hr >> 2, hr1=hr >> 1 & 1, cr1=cr >> 1, ncr0=1 - (cr & 1), nbp=1 - bp, dag=m['ag'], dnag=1 - m['ag'], ngm2=1 - (gm >> 2), ngm1=1 - (gm >> 1 & 1), ngm0=1 - (gm & 1), nv0=1 - (m['v'] & 1), coco=1 - m['coco3'])
def video(i, m):                                                       # row length as documented (bytes, without the 5/4 of the wide rows), FF9D-FF9F and SAM F0-F6 at random
    q = random.Random(i); at, tx = 1 - m['ncr0'], m['nbp']; m['base'] = (32 << m['hr2'] << at if tx else 16 << (m['hr2'] << 1 | m['hr1'])) if m['coco3'] else 16 if m['ag'] and m['v'] & 1 else 32
    m |= dict(d=q.getrandbits(7), hven=int(q.random() < .2), e=q.getrandbits(8), g=q.getrandbits(8), sam=q.getrandbits(7))
    m['start'] = m['g'] >> 5 << 16 | (((m['g'] & 31) << 2 | m['e'] >> 6) if m['coco3'] else m['sam']) << 9 | (m['e'] & 63) << 3; return m
MODE = [video(i, more(i, m)) for i, m in enumerate(MODE)]
VID = {('vlow86', n): (f'd{i}', 0) for i, n in enumerate(('H16679_3', 'H18948', 'H18001_2', 'W6383', 'V5319', 'H6734', 'H7017'))} | {('vlow86', n): (f'd{i}', 1) for i, n in enumerate(('V5631', 'V5659', 'H18176', 'H6244', 'V5715', 'H6804', 'V5260'))}
VID |= {('vlow86', n): (f'e{i}', 1) for i, n in enumerate(('V5487', 'W15733', 'V5697', 'V4713', 'V5527_2', 'V5437'))} | {('vhigh86', n): (f'e{i+6}', 1) for i, n in enumerate(('V12443', 'H14169_4'))} | {('vlow86', 'V5300'): ('hven', 0)}
VID |= {('vhigh86', n): (f'g{i}', 1) for i, n in enumerate(('V13822_2', 'V12616', 'H17850', 'H16593', 'H18644', 'V12140', 'V13844_2', 'V13813_2'))} | {('vhigh86', n): (f'sam{i}', 1) for i, n in enumerate(('H18551_2', 'V9965', 'H15338_2', 'V12673', 'H18465_2', 'V11254', 'V9713'))}
VID = {k: v for k, v in VID.items() if any(key(*k) == key(k[0], n) for c in M[k[0]]['P'] for n, v2 in c[3]) and at(*k) not in drv}; IN |= {at(*k): ('n_' if inv else '') + n for k, (n, inv) in VID.items()} | {at('vhigh86', n): '0' for n in ('V4780', 'W17062')}
mode = lambda lane: MODE[lane * 37 % 64]; bit = lambda k, m: m[k] if k in m else m[k[:-1]] >> int(k[-1]) & 1; word = lambda k: (1 << 64) - 1 - word(k[2:]) if k[:2] == 'n_' else sum(bit(k, mode(l)) << l for l in range(64))
def ends(m, r):                                                        # on which line of the row the row ends: the documented lines per row; CoCo 1/2: lines per row MEASURED by Luc Dion (gime-measurements)
    c = m['lpr'] if m['coco3'] else 6 if not m['ag'] else (2, 2, 2, 1, 1, 0, 0, 0)[m['v']]
    return (1, r & 1, r >> 1 & 1, r >> 3, r >> 3 & r, r >> 3 & r >> 1, r >> 3 & r >> 1 & r, 0)[c] & 1
both = {p: IN[p] for p in drv if p in IN}; assert not both, ('driven, and given from outside', both)
free = {p for k, b, c, r, P in cells for p in P} - set(drv) - set(IN); assert not free, free
print(f'ok: {len(cells)} cells, {len(LINK.split("|"))} wires shared between blocks, each the same metal in both, {len(EYE.split("|")) + 1} more by eye, no other metal shared; one driver per wire; outside only: crystal, RESET, TEST, register bits')
OUT = dict(ck16=('clock86', 'V22535', 1), ck32=('clock86', 'V22645', 0), load=('clock86', 'V22583', 1), ck64=('clock86', 'V22732', 0), ck128=('clock86', 'V23204', 0), strobe=('vcount86', 'V17515', 0), hsync=('hline86', 'V9596', 0), vsync=('vcount86', 'V19349', 0), border=('vcount86', 'V18177', 0), vblank=('vcount86', 'H8961', 0))
SF = {b: [[at(b, n) for n, v in P] for k, c, r, P in M[b]['P'] if k == 'SFF'] for b in ('vlow86', 'vhigh86')}
A = [q[1] for q in SF['vlow86'][7:] + SF['vhigh86']]; X = [q[1] for q in SF['vlow86'][:7]]; assert len(A) == 16                                    # Q of row start A3-A18 and of the FF9F counter
PIN = [at('vhigh86', n) for n in 'V6794 V8421_2 V6677 V12373 V10949 V11133 V8393 V9592 V8778 H18601 V7314 H20596 H18950_3 V12724 H21516 V13157'.split()]; VIS = at('hline86', 'V6517')
ROW = [at('row86', n) for n in ('V6665', 'H8554_2', 'W9316', 'V6353')]
def code(cells):
    ids = {}; I = lambda p: IN.get(p) or f'v[{ids.setdefault(p, len(ids))}]'; J = lambda op, a: '(' + op.join(a) + ')'; g = []; q = []; ns = 0
    for k, b, c, r, P in cells:
        a = [I(p) for p in P]; o = lambda i: int(I(P[i])[2:-1])
        if k in ('FF', 'TFF', 'DFF', 'RFF', 'LAT', 'SFF'):
            s = ns; ns += 2                                             # s[] = value held, s[+1] = clock before (or first half)
            if k in ('FF', 'TFF', 'DFF'):
                ck, clr, d = a[-1], '~0ull' if k == 'DFF' else a[2], a[3] if k == 'FF' else a[2] if k == 'DFF' else f'~s[{s}]'
                q.append(f'{{u64 r={ck}&~s[{s+1}]; s[{s+1}]={ck}; s[{s}]=((s[{s}]&~r)|(({d})&r))&{clr};}}'); Q = f's[{s}]'
            elif k == 'SFF': q.append(f'{{u64 r={a[4]}&~s[{s+1}]; s[{s+1}]={a[4]}; s[{s}]=((s[{s}]^r)|~{a[2]})&{a[3]};}}'); Q = f's[{s}]'        # clear wins over set
            elif k == 'RFF': q.append(f's[{s+1}]=((s[{s+1}]&~{a[3]})|({a[5]}&{a[3]}))&{a[2]}; s[{s}]=((s[{s}]&~{a[4]})|(s[{s+1}]&{a[4]}))&{a[2]};'); Q = f's[{s}]'
            else: q.append(f's[{s}]=((s[{s}]&~{a[3]})|({a[5]}&{a[3]}))&{a[2]};'); Q = f's[{s}]'
            t = (1, 0) if k == 'LAT' else (0, 1); g += [(o(t[0]), '~' + Q), (o(t[1]), Q)]; continue
        if k == 'DEC8':
            for i in range(8): g.append((o(3 + i), '~' + J('&', [x if i >> (2 - j) & 1 else '~' + x for j, x in enumerate(a[:3])])))
            g[-8] = (g[-8][0], g[-8][1][1:]); continue                  # output 000 leaves the cell inverted
        g.append((o(0), {'NAND': lambda: '~' + J('&', a[1:]), 'AND': lambda: J('&', a[1:]), 'OR': lambda: J('|', a[1:]), 'NOR': lambda: '~' + J('|', a[1:]), 'INV': lambda: '~' + a[1], 'BUF': lambda: a[1], 'MUX': lambda: f'(({a[1]}&{a[3]})|(~{a[1]}&{a[2]}))', 'MUX4': lambda: f'(({a[2]}&(({a[1]}&{a[3]})|(~{a[1]}&{a[4]})))|(~{a[2]}&(({a[1]}&{a[5]})|(~{a[1]}&{a[6]}))))',
            'AOI21': lambda: f'~({a[1]}|({a[2]}&{a[3]}))', 'AOI211': lambda: f'~(({a[1]}&{a[2]})|{a[3]}|{a[4]})', 'OAI21': lambda: f'~({a[1]}&({a[2]}|{a[3]}))', 'OAI211': lambda: f'~(({a[1]}|{a[2]})&{a[3]}&{a[4]})'}[k]()))
    n = len(ids); w = [('~' if inv else '') + I(root(key(b, x))) for b, x, inv in OUT.values()]; rnd = random.Random(1986); nl = '\n'
    init = nl.join(f's[{i}]={rnd.getrandbits(64)}ull;' for i in range(ns)); rel = [0, 0, 0, 0]
    for i in range(64): rel[i >> 4] |= 1 << i
    return f'''#include <stdio.h>
#include <string.h>
typedef unsigned long long u64; static u64 v[{n}],w[{n}],s[{ns}],ck,rst,test=~0ull,dc[10],od,oh,ld[64]; 
{"".join(f"static const u64 {k}={word(k)}ull;" for k in (*REG, *DOT, *sorted({n for n in IN.values() if n not in REG and n not in DOT and (n[:2] == 'n_' or n in {v[0] for v in VID.values()})})))}
static const u64 h50=0xAAAAAAAAAAAAAAAAull,lpf0=0xCCCCCCCCCCCCCCCCull,lpf1=0xF0F0F0F0F0F0F0F0ull,narrow=0xFF00FF00FF00FF00ull; static int worst; static u64 va[16],vx[7],vp[16],vl[4],vis,bad,ox;
static int settle(int first){{int k; for(k=0;k<200;k++){{ {nl.join(q)}
u64 d=0; {nl.join(f"w[{i}]={e};" + (f" if(first)v[{i}]=w[{i}];" if 1 else "") for i, e in g)}
d=memcmp(v,w,sizeof v); memcpy(v,w,sizeof v); if(!d) break;}} if(k>worst&&!first)worst=k; return k;}}
int main(void){{ {init}
u64 old[{len(w)}]; settle(1); settle(1); long T=4800000; for(long t=0;t<T;t++){{ ck=(t&1)?0:~0ull; if(t==4000)rst|={rel[0]}ull; if(t==4013)rst|={rel[1]}ull; if(t==4040)rst|={rel[2]}ull; if(t==4777)rst|={rel[3]}ull;
int k=settle(0); if(k>=200){{printf("X %ld\\n",t);return 1;}} u64 now[]={{ {",".join(w)} }}; {{u64 d={I(at('row86','V11453'))},h=now[{list(OUT).index('strobe')}],c=d&~od; od=d; for(int b=0;b<10;b++){{u64 x=dc[b]&c; dc[b]^=c; c=x;}}
for(u64 z=h&~oh;z;z&=z-1){{int l=__builtin_ctzll(z); u64 n=0; for(int b=0;b<10;b++){{n|=(dc[b]>>l&1)<<b; dc[b]&=~(1ull<<l);}} if(t>1300000&&n!=ld[l]){{ld[l]=n;printf("D %d %d\\n",l,(int)n);}}}} oh=h;}}
if(t>1300000){{ u64 now0; {"".join(f"va[{i}]={I(p)};" for i, p in enumerate(A))}{"".join(f"vx[{i}]={I(p)};" for i, p in enumerate(X))}{"".join(f"vp[{i}]={I(p)};" for i, p in enumerate(PIN))}{"".join(f"vl[{i}]={I(at('vcount86', n))};" for i, n in enumerate(('V20409', 'V19662', 'V19817', 'V19879')))}vis={I(VIS)};
if(t%16==7){{u64 c=0; for(int i=0;i<16;i++){{u64 a=i<2?va[i]&vis:va[i],b=i<5?vx[i+2]:0,z=a^b^c; c=(a&b)|(c&(a^b)); if(i>1&&i<6)z=(z&vis)|(vl[(i-1)&3]&~vis); bad|=z^vp[i];}}}}
now0=ox^vx[0]; ox=vx[0]; if(t>3000000&&t<3000000+3648*17) for(int l=0;l<64;l++){{ if(now0>>l&1) printf("C %d %ld %d\\n",l,t,(int)(vis>>l&1)); if(t%32==7&&!(vis>>l&1)){{int q=vx[0]>>l&1|(vx[1]>>l&1)<<1; for(int i=0;i<6;i++)q|=(vp[i]>>l&1)<<(i+2); printf("F %d %d\\n",l,q);}} }} }} 
for(int i={0};i<{len(w)};i++){{u64 c=t?(now[i]^old[i]):0; old[i]=now[i]; if(i=={list(OUT).index('strobe')}&&t>1300000) for(u64 z=c&~now[i];z;z&=z-1){{int l=__builtin_ctzll(z);int A=0,X=0;for(int j=0;j<16;j++)A|=(va[j]>>l&1)<<(j+3);for(int j=0;j<7;j++)X|=(vx[j]>>l&1)<<j; printf("R %d %d %d %d %d\\n",l,(int)({"|".join(f"(({I(p)}>>l&1)<<{j})" for j, p in enumerate(ROW))}),(int)(now[{list(OUT).index('border')}]>>l&1),A,X);}} if(i<5&&(t<12000||t>28000))continue; while(c){{int l=__builtin_ctzll(c);c&=c-1;printf("%d %d %ld %d\\n",i,l,t,(int)(now[i]>>l&1));}}}}}}
printf("B %llu\\n",bad); printf("W %d\\n",worst); }}'''
def run(cells):
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.c', 'w').write(code(cells)); subprocess.run(['cc', '-O2', '-w', '-o', d + '/a', d + '/a.c'], check=True); return subprocess.run([d + '/a'], capture_output=True, text=True).stdout
def judge(txt, talk=False):
    ev = {}; bad = []; name = list(OUT); tab = {}; rows = {}; seen = 0; dots = {}; cnt = {}; ref = {}; carry = 0
    for l in txt.splitlines():
        if l[0] == 'R': _, lane, *x = l.split(); rows.setdefault(int(lane), []).append(tuple(map(int, x))); continue
        if l[0] == 'C': _, lane, t, x = l.split(); cnt.setdefault(int(lane), []).append((int(t), int(x))); continue
        if l[0] == 'F': _, lane, x = l.split(); ref.setdefault(int(lane), []).append(int(x)); continue
        if l[0] == 'B':
            if l != 'B 0': return [('address at the pins is not row start + counter, or the scan line in blanking; cases', bin(int(l[2:])).count('1'))]
            continue
        if l[0] == 'D': _, lane, x = l.split(); dots.setdefault(int(lane), []).append(int(x)); continue
        if l[0] in 'XW': 
            if l[0] == 'X': return ['does not settle at ' + l]
            deep = l; continue
        i, lane, t, x = map(int, l.split()); ev.setdefault((name[i], lane), []).append((t, x))
    for lane in range(64):
        h50, l0, l1, nar = (lane >> i & 1 for i in range(4)); E = lambda n: ev.get((n, lane), []); up = lambda n: [t for t, x in E(n) if x and (t > 1300000 or n in name[:5])]
        def per(n):
            u = up(n); return {b - a for a, b in zip(u, u[1:])}
        def high(n): e = [q for q in E(n) if q[0] > 1300000]; return {b[0] - a[0] for a, b in zip(e, e[1:]) if a[1]}
        frame = 314 if h50 else 263; pic = {(0, 0): (192, 192), (0, 1): (199, 201), (1, 1): (225, 225)}.get((l1, l0))
        want = dict(ck16=({32}, per('ck16')), ck32=({64}, per('ck32')), load=({16}, per('load')), line=({3648}, per('strobe')), hsync=({320}, high('hsync')), frame=({3648 * frame}, per('vsync')),
                    border=({3648 * (frame - pic[h50])} if pic else set(), high('border')), blankings=({3648 * frame}, per('vblank')), blanking=({3648 * 8}, high('vblank')), vsync=({3648 * 4}, high('vsync')),
                    ck64=(28, len({t % 3648 for t in up('ck64')})), ck128=(14, len({t % 3648 for t in up('ck128')})))       # the same places in every line
        for k, (a, b) in want.items():
            if a != b: bad.append((lane, k, a, sorted(b)[:4] if isinstance(b, set) else b))
        if bad: return bad
        s, h, c = up('strobe')[5], up('hsync'), [t for t, x in E('ck32') if x][5]; tab[lane] = ((s - max(q for q in h if q < s)) / 2, (s - c) % 64 / 2, {x / 3648 for x in high('vsync')}, {x / 3648 for x in high('vblank')}, {x / 3648 for x in high('border')}, frame)
    for lane, q in rows.items():                                       # the line of the row shown on every line, against the documentation
        m = mode(lane); was = None
        for n, (x, b, a, d) in enumerate(q):
            if was is not None:
                r = m['f'] if was[1] else (was[0] + 1) % 16            # sync's end counts; in the border FF9C holds the counter
                last = ends(m, r)
                if last: r = 0 if m['coco3'] else m['f']               # the picture start takes the row end
                x5 = 1 - (lane >> 3 & 1); step = 256 if m['hven'] else 16 if m['base'] == 16 else m['base'] * (4 + x5) // 4             # 20 bytes: the chip steps 16; HVEN: rows of 256
                if b: want = m['start']
                else:
                    want = was[2] + (step if last else 0)
                    if last and not m['hven'] and m['base'] * (4 + x5) == 160 and was[2] >> 3 & 31 == 27: want -= 256; carry += 1        # the carry this chip misses with rows of 40 bytes (confirmed on hardware by Luc Dion)
                if a != want % (1 << 19): return [('row start', m, 'line', n, 'is', hex(a), 'not', hex(want), 'before', was)]
                if d != m['d']: return [('FF9F counter at the picture start', m, d)]
                if not b:
                    seen += 1
                    if x != r: return [(lane, 'row line', m, 'line', n, 'is', x, 'not', r)]
            was = (x, b, a)
    q = [(l, dots.get(l), mode(l)) for l in range(64) if len(dots.get(l, [])) != 1 or mode(l)['dots'] not in (0, dots[l][0])]          # dot clock pulses from one picture start to the next, the same number on every line
    if q: return [('dots per line', *q[0], len(q))]
    for l in range(64):                                                # the FF9F counter: one step (2 bytes) every CK/16, 32, 64, 128 for rows of 128, 64, 32, 16 (160, 80, 40, 20) bytes; CK/16 in blanking, all 256 refresh rows in 16 lines
        c, p = cnt[l], 32 * 128 // mode(l)['base']; L = [t for t, x in ev[('strobe', l)] if not x]; pre = lambda t: max(q for q in L if q <= t)
        w = {v[0] - u[0] for u, v in zip(c, c[1:]) if u[1] and v[1] and u[0] - pre(u[0]) < 2560 and pre(u[0]) == pre(v[0])}     # from the load to the end of the picture, 80 counts
        h = {v[0] - u[0] for u, v in zip(c, c[1:]) if not u[1] and not v[1]}
        if h != {32} or w != {p} or len(ref[l]) < 256 or len(set(ref[l])) != 256: return [('counter rate or refresh', l, mode(l), p, w, h, len(ref[l]), len(set(ref[l])))]
    if seen < 20000: return [('too few lines looked at', seen)]
    if talk: print(f'  line of the row right on all {seen} picture lines, {len({tuple(mode(l).values()) for l in rows})} modes and FF9C values'); print(f'  video address: row start right on every line (loaded in the border, one row further at each row end; {carry} times the lost carry of the 40-byte rows), counter rate right for every row length, address at the pins = sum, all 256 refresh rows in 16 lines'); print('  dot clock pulses per line as documented, the same on every line:', *(f'{n} ({sum(mode(l)["dots"] == n for l in range(64))} cases)' for n in (912, 456, 228, 114)), '; not documented, 1024 or 1280 dots:', *(dots[l][0] for l in range(64) if not mode(l)['dots']))
    if len({v[1] for v in tab.values()}) != 1: return [('the strobe falls at different places of crystal/32', {v[1] for v in tab.values()})]
    d = {n: {v[0] for l, v in tab.items() if (l >> 3 & 1) == n} for n in (0, 1)}
    if d != {0: {328}, 1: {456}}: return [('picture start after sync', d)]     # sync starts at count 112.5 of 114, the picture at 19 or 27: 20.5 and 28.5 counts of 16
    if talk:
        for l in range(8): print(f'  {"50" if l & 1 else "60"} Hz, size {l >> 2 & 1}{l >> 1 & 1}: frame {tab[l][5]} lines, border {tab[l][4] or "never changes"}, blanking {tab[l][3]}, field sync {tab[l][2]} lines')
        print(f'  picture start after sync, crystal clocks: wide {d[0]}, narrow {d[1]}; deepest settling: {deep[2:]} gate steps')
    return []
def brk(kind, b, col, row, f): L = [list(c) for c in cells]; q = [c for c in L if c[:4] == [kind, b, col, str(row)]]; assert len(q) == 1, (kind, b, col, row, len(q)); q[0][4] = f(list(q[0][4])); return L
C = {n: at('clock86', n) for n in ('H14978', 'H14941', 'V20591', 'V21354')}
BAD = {'crystal/16 counts without crystal/2': brk('NOR', 'clock86', 0, 14321, lambda p: p[:3] + [p[2]]), 'line logic released by RESET itself': None, 'b1 clocked by the true output of b0': brk('FF', 'vcount86', 5, 12282, lambda p: p[:4] + [at('vcount86', 'V20409')]),
       'strobe turned over': brk('BUF', 'clock86', 18, 18981, lambda p: p)}
z = brk('BUF', 'clock86', 18, 18981, lambda p: p); [c.__setitem__(0, 'INV') for c in z if c[:4] == ['BUF', 'clock86', 18, '18981']]; BAD['strobe turned over'] = z
z = [list(c) for c in cells if c[1:4] != ('clock86', 2, '11591')]; m = at('clock86', 'V22837'); [c.__setitem__(4, [C['V20591'] if p == m else p for p in c[4]]) for c in z]; BAD['line logic released by RESET itself'] = z
BAD['rows cleared in the old modes too'] = brk('NAND', 'row86', 16, 9356, lambda p: [p[0], p[1], p[1]]); BAD['row counter runs on early sync'] = brk('INV', 'row86', 18, 11063, lambda p: [p[0], at('row86', 'V5711')])
BAD['dot clock without crystal/8'] = brk('NAND', 'dot86', 1, 19411, lambda p: [p[0], p[2], p[2], p[3]]); BAD['one rate gate without HRES2'] = brk('NAND', 'dot86', 0, 20146, lambda p: p[:2] + p[3:])
BAD['row start loaded with FF9D in the old modes too'] = brk('MUX', 'vhigh86', 11, 18584, lambda p: [p[0], p[1], p[3], p[3]]); BAD['no carry from A5 to A6'] = brk('INV', 'vhigh86', 16, 3275, lambda p: [p[0], at('vlow86', 'V6206')])
BAD['blanking leaves out the scan line on A6'] = brk('MUX', 'vhigh86', 11, 14116, lambda p: [p[0], p[1], p[3], p[3]])
with ThreadPoolExecutor(6) as ex: R = list(ex.map(run, [cells] + list(BAD.values())))
r = judge(R[0], True); print('ok: all 64 cases: line, sync, frame, picture height and load pulse as measured, the same for every power-on state and moment of RESET' if not r else ('FAILS', r[:6])); fail = bool(r)
for n, t in zip(BAD, R[1:]): w = judge(t); print('broken copy', f'({n})', 'fails, as it should' if w else 'NOT CAUGHT'); fail |= not w
sys.exit(fail)
