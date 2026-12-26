# The letters of the 1987: the sixteen screen latches in two stages (character and attribute byte), the eight latches between RAM and processor, and the letter shift register.
# Script-made netlist (chip87.csv). Storage cells are followed pin to pin; the gates that clock, load and clear them are proved against the hand-read modules in ../verilog.
# The shift register has one long cell per dot: switch (font dot or the dot before), flip-flop and a driver to the processor's data wire for the test bit. In chip87.csv they are N87_TXT, the first one,
# without a switch, N87_TX0. Pins: output, load, font dot, dot before, clock and its inverse, clear, test, data wire.
import copy, random, sys
from blk87 import *
RAMD = {0: '10,3284,BUF', 1: '13,3910,BUF', 2: '13,5344,BUF', 3: '13,3666,BUF', 4: '12,3283,BUF', 5: '10,3738,BUF', 6: '12,3561,BUF', 7: '13,4261,BUF'}   # input buffer of each RAM data pin
CPUD = {0: '21,18528', 1: '20,18070', 2: '20,18524', 3: '19,17584', 4: '15,18457', 5: '17,17097', 6: '16,18000', 7: '18,14095'}                         # the processor's data wires, as in check_regs87.py
#      first stage, character; second; first stage, attribute; second; latch to the processor and its driver
LATCH = {0: ((2, 5380), (2, 8347), (2, 4578), (1, 4638), (9, 4562), (9, 4640)), 1: ((4, 8205), (1, 8001), (4, 8628), (3, 7861), (7, 10949), (7, 11039)),
         2: ((4, 9702), (2, 7930), (4, 9282), (3, 7441), (7, 11509), (7, 11599)), 3: ((4, 7368), (1, 7336), (4, 6076), (0, 4371), (7, 6760), (7, 6850)),
         4: ((2, 4542), (0, 3949), (2, 3110), (0, 3535), (9, 3481), (9, 3571)), 5: ((3, 3738), (2, 5798), (2, 3528), (1, 3499), (9, 4039), (9, 4129)),
         6: ((4, 6948), (2, 6217), (4, 6494), (3, 8732), (7, 7321), (7, 7411)), 7: ((4, 5658), (3, 6008), (4, 7787), (3, 9150), (8, 11271), (8, 11355))}
CHAIN = ['2,10434', '0,10617', '1,10441', '0,11488', '1,11487', '2,11488', '3,10612']; STROBE = {'char': '5,7778', 'attr': '5,6939', 'second': '6,9741', 'cpu': '10,3874'}
def cell(c, r, *k):
    q = min((abs(d['rows'][0] - r), i) for i, d in enumerate(CL) if d['col'] == c and d['kind'] in k); assert q[0] <= 14, (c, r, k, CL[q[1]]); return q[1]
LT = {b: [cell(*p, 'TRI' if n == 5 else 'LAT') for n, p in enumerate(q)] for b, q in LATCH.items()}; TX = [pinof(p)[0] for p in CHAIN]; P1 = lambda p: pinof(p); W = {k: P1(p) for k, p in STROBE.items()}
RD = {b: P1(p) for b, p in RAMD.items()}; CD = {b: P1(p + ',LAT') for b, p in CPUD.items()}; RST = pinof('14,13603'); CK = P1('1,10865,CKB'); DOT = P1('11,4820'); OR_ = P1('3,10409,OR'); CLR = P1('0,10895,NOR')
TB = P1('36,14782,AND'); LD = P1('12,10776,BUF'); EN = {b: LT[b][5] for b in LT}
def judge(C):
    E = []; w = lambda p: C[p[0]]['net'][p[1]]; ph = {}; rst = w(RST); cpu = {b: w(p) for b, p in CD.items()}; ram = {b: w(p) for b, p in RD.items()}
    for d in C:
        if d['kind'] == 'CKH': ph[d['net'][0], d['net'][1]] = d['net'][2]
    if len({*cpu.values(), *ram.values()}) != 16: E.append('data wires')
    def lat(b, n, strobe, d):
        a = C[LT[b][n]]['net']; g = ph.get((a[3], a[4]))
        if g != w(W[strobe]): E.append((b, n, 'strobe', g))
        if a[2] != rst: E.append((b, n, 'reset', a[2]))
        if a[5] != d: E.append((b, n, 'data', a[5]))
        return a[0]
    for b in LT:
        lat(b, 1, 'second', lat(b, 0, 'char', ram[b])); lat(b, 3, 'second', lat(b, 2, 'attr', ram[b])); lat(b, 4, 'cpu', ram[b])
        if C[LT[b][5]]['net'][0] != cpu[b]: E.append((b, 'bus', C[LT[b][5]]['net']))
    en = {C[EN[b]]['net'][1] for b in EN}
    if len(en) != 1: E.append(('enable', en))
    dots = []; before = None
    for n, i in enumerate(TX):
        a = C[i]['net']
        if n == 0: a = [a[0], None, None, a[1]] + a[2:]; low = a[3]
        elif a[3] != before: E.append((n, 'dot before', a[3]))
        if n and a[1] != w(OR_): E.append((n, 'load', a[1]))
        if n: dots.append(a[2])
        for k, v in ((4, C[CK[0]]['net'][0]), (5, w(CK)), (6, w(CLR)), (7, w(TB)), (8, cpu[n])):
            if a[k] != v: E.append((n, 'pin', k, a[k]))
        before = a[0]
    if dots[-1] != low or low in DRV and C is CL or len(set(dots)) != 6: E.append(('dots', dots, low))
    if C[CK[0]]['net'][2] != w(DOT): E.append('dot clock')
    o = C[OR_[0]]['net']
    if set(o[1:]) != {w(TB), w(LD)}: E.append(('load or', o))
    return E
ok = True; bad = judge(CL); print('wiring', 'DIFFERS' if bad else 'ok', '24 latches, 8 drivers, 7 dots', *bad[:6], sep='  '); ok &= not bad
used = [(i, j) for i in {x for q in LT.values() for x in q} | set(TX) | {OR_[0]} for j in range(len(CL[i]['net'])) if (i, j) not in NOW and not (CL[i]['kind'] == 'LAT' and j == 1) and not (CL[i]['kind'] == 'TRI' and j == 2) and i != OR_[0] or i == OR_[0] and j]
used = [(i, j) for i, j in used if (j or i not in {LT[b][n] for b in LT for n in (1, 3, 4)} | {TX[6]}) and not (j == 2 and i in TX[1:6])]      # not judged here: wires that leave this block (check_colour87.py names them by the same latches) and the five wires from the font ROM, which is no cell of the list
rng = random.Random(1); nets = sorted({n for d in CL for n in d['net']}); caught = 0; miss = []
for i, j in used:
    C = list(CL); C[i] = copy.deepcopy(CL[i]); C[i]['net'][j] = rng.choice([n for n in nets if n != CL[i]['net'][j]]); r = bool(judge(C)); caught += r; miss += [] if r else [(CL[i]['col'], CL[i]['kind'], CL[i]['rows'][0], j)]
print('one pin moved to another wire:', caught, 'of', len(used), 'caught', *miss[:9]); ok &= caught == len(used)
Q3 = '26,15101'
if __name__ == '__main__':
    g = {Q3 + ',SFF': 'r3', '26,15171,SFF': '~r3', '14,13603': 'rst_n', '12,10776': 'ld', '11,4820': 'dot'}
    ring = CL[W['second'][0]]['net'][2]; g[ring] = 'r1n'
    ok &= run('text87', 'input r3, rst_n, ld, dot, r1n', '  wire clr; gime87_dotclear d(.row3(r3),.reset_n(rst_n),.clr_n(clr));', {'0,10895,NOR': 'clr', '6,9741': '~(ld & dot & r1n)', '1,10865,CKB': 'dot', '1,10830,CKB': '~dot'}, g, ['gime87_burst.v'], mut=9)
    sys.exit(not ok)
