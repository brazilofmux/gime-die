# The memories of the 1987 and the processor's data port: font ROM, palette, memory mapper, and the eight slices beside the data pins.
# Inside they are no library cells. In chip87.csv each is one entry in column -1, with one pin per wire that crosses its edge (row, wire):
#   N87_FONT  five dots out (left dot first), font bits 6 and 5, character bits 4-0, row bits 2-0, latch clock
#   N87_PAL   six colour bits out (R1 G1 B1 R0 G0 B0), number bits 3-0, read, write, data in D5-D0
#   N87_MAP   six address bits out (A18-A13), number bits 3-0, read, write, data in D5-D0
#   N87_PORT  data wire, direction (high = the chip drives the pin); eight of them, D0 first
# Checked here: every one of these wires is the documented one, that is the wire of a cell that another check has proved. Each single wrong wire must be noticed.
# NOT checked: the order of the number bits inside palette and mapper (nobody can see it from outside: reading and writing use the same wires), and the order of the character bits at the
# font ROM's own decoder. For the ROM it follows from use: with the contents as read from the die, any other order would show wrong letters.
import contextlib, copy, io, random, sys
from blk87 import *
with contextlib.redirect_stdout(io.StringIO()): from check_text87 import CPUD, TX, LT, W          # the letter cells and latches, checked there
MEMS = {k: [i for i, d in enumerate(CL) if d['kind'] == k] for k in ('N87_FONT', 'N87_PAL', 'N87_MAP', 'N87_PORT')}
FONT, PAL, MAP = (MEMS[k][0] for k in ('N87_FONT', 'N87_PAL', 'N87_MAP')); PORT = MEMS['N87_PORT']
CPU = [pinof(CPUD[b] + ',LAT') for b in range(8)]
NUM = {PAL: ['0,9217', '0,9635', '0,9425', '4,9252'], MAP: ['23,16594', '24,14047', '23,13564', '24,14542']}           # number switches, bit 3 first: check_mmu87.py, check_regsel87.py
CTL = {PAL: ['19,13494,OR', '19,13957,BUF'], MAP: ['17,13774,NOR', '19,13364,BUF']}                                     # read, write: check_mmu87.py
ROWBIT = ['28,14958,SFF', '32,13907,SFF', '33,14573,SFF']                                                               # row counter, bit 2 first: check_vcount87.py
FBIT = ['0,5314,NAND', '0,5895,NAND']                                                                                   # font bits 6 and 5: check_colour87.py
COLOUR = ['2,9528,FF', '2,9706,FF', '1,9322,FF', '3,9534,FF', '2,8448,FF', '1,9143,FF']                                 # palette flip-flops R1 G1 B1 R0 G0 B0, data pins
OFF = ['22,13913', '24,13384', '22,13386', '23,13947', '23,13389', '24,13774']                                          # off switches A18-A13: check_mmu87.py
DRIVE = '16,13366,BUF'
want = []                                                    # (memory pin, pin of a known cell)
want += [((FONT, n), (TX[5 - n], 2)) for n in range(5)]      # TX[1] holds the dot nearest the end of the line: the ROM's right dot, bit 0
want += [((FONT, 5 + n), pinof(p)) for n, p in enumerate(FBIT)] + [((FONT, 7 + n), (LT[4 - n][0], 0)) for n in range(5)] + [((FONT, 12 + n), pinof(p)) for n, p in enumerate(ROWBIT)] + [((FONT, 15), W['char'])]
for m, o in ((PAL, COLOUR), (MAP, OFF)):
    want += [((m, n), pinof(p)) for n, p in enumerate(o)] + [((m, 6 + n), pinof(p)) for n, p in enumerate(NUM[m])] + [((m, 10 + n), pinof(p)) for n, p in enumerate(CTL[m])] + [((m, 12 + n), CPU[5 - n]) for n in range(6)]
want += [((i, 0), CPU[b]) for b, i in enumerate(PORT)] + [((i, 1), pinof(DRIVE)) for i in PORT]
FF = [pinof(p)[0] for p in COLOUR]; RST = pinof('14,13603')
def judge(C):
    w = lambda p: C[p[0]]['net'][p[1]]; E = [(C[a[0]]['kind'], a[1], w(a), 'not', w(b)) for a, b in want if w(a) != w(b)]
    if len({w(a) for a, _ in want if a[0] == FONT}) != 16 or any(len({w((m, j)) for j in range(18)}) != 18 for m in (PAL, MAP)): E.append('two pins on one wire')
    for n, i in enumerate(FF):
        a = C[i]['net']
        if a[2] != w(RST) or a[4] != C[DOTCK[0]]['net'][DOTCK[1]]: E.append(('colour flip-flop', n))
    return E
DOTCK = pinof('11,4820')                                     # the dot clock's driver
ok = all(len(MEMS[k]) == n for k, n in (('N87_FONT', 1), ('N87_PAL', 1), ('N87_MAP', 1), ('N87_PORT', 8))); bad = judge(CL)
print('wiring', 'DIFFERS' if bad or not ok else 'ok', 'font ROM 16 wires, palette 18, mapper 18, data port 16, six colour flip-flops', *bad[:8], sep='  '); ok &= not bad
drv = [a for a, _ in want]; ow = [(m, j) for m, k in ((FONT, 5), (PAL, 6), (MAP, 6)) for j in range(k)]; one = all(DRV[CL[i]['net'][j]] == (i, j) for i, j in ow)
print('each output is the only driver of its wire' if one else 'AN OUTPUT WITH A SECOND DRIVER'); ok &= one
rng = random.Random(1); nets = sorted({n for d in CL for n in d['net']}); near = sorted({CL[i]['net'][j] for i, j in drv}); c = [0, 0]; miss = []
for i, j in sorted(drv) + [(i, j) for i in FF for j in (2, 4)]:
    for q, pool in enumerate((nets, near)):                  # any other wire of the chip, and another wire of the memories themselves (two neighbours swapped is the likely mistake)
        C = list(CL); C[i] = copy.deepcopy(CL[i]); C[i]['net'][j] = rng.choice([n for n in pool if n != CL[i]['net'][j]]); r = bool(judge(C)); c[q] += r; miss += [] if r else [(CL[i]['kind'], j)]
print('one pin moved to another wire:', c, 'of', len(drv) + 12, 'each caught', *miss[:9]); ok &= min(c) == len(drv) + 12
if __name__ == '__main__':
    ok &= run('port87', 'input rw, own, e1, e2', '', {'16,13366': 'rw & (own | e1 | e2)'}, {'34,15727': '~(own | e1 | e2)', '16,14083': 'rw'}, [], mut=9)
    sys.exit(not ok)
