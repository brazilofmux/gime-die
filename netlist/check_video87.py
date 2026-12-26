# The last stretch of the picture on the 1987: border colours, FF9A or palette, blanking, the six drivers to the R, G, B pads; the colour phase line, the burst gate and the three
# composite levels; the speed bit, E and Q. Script-made netlist (chip87.csv) against ../verilog/gime87_border.v, gime87_composite.v, gime87_eq.v.
import sys
from blk87 import *
def pins(p): return CL[pinof(p)[0]]['net']
R = 'R1 G1 B1 R0 G0 B0'.split()
CELL = ['5,9079', '5,9845', '7,9980', '6,10613', '5,8065', '6,8694']                                      # border cells, outputs, bits 5 to 0
FF_ = ['2,9108,FF', '2,10126,FF', '1,9742,FF', '3,9954,FF', '2,8868,FF', '1,8723,FF']                     # palette flip-flops, one of their two outputs
F9A = ['5,11562,LAT', '3,11566,LAT', '8,10160,LAT', '6,11560,LAT', '4,11320,LAT', '8,10580,LAT']          # FF9A latches D5-D0, data pins (check_regs87.py)
DRV_ = ['5,5933', '8,3255', '8,3421', '8,4616', '7,3170', '9,7714']                                        # drivers of the pads
given = {}
for i in range(6): q = pins(FF_[i]); given[q[1]] = f'pal[{5 - i}]'; given[q[0]] = f'~pal[{5 - i}]'; q = pins(F9A[i]); given[q[0]] = f'f9a[{5 - i}]'; given[q[1]] = f'~f9a[{5 - i}]'
for p, n in (('27,13704', 'coco'), ('27,14122', 'ag'), ('26,14159', 'gm1'), ('26,13356', 'gm2'), ('29,13387', 'css')):
    q = pins(p + ',LAT'); given[q[0]] = n; given[q[1]] = '~' + n
f = [pins(p) for p in FF_]; assert len({(q[2], q[4]) for q in f}) == 1 and len({q[3] for q in f}) == 6; print('six palette flip-flops: one dot clock, one clear (reset), six data wires')
given.update({'8,6737': 'hbl', '21,16736': 'vbl', '7,4051,DFF': 'bh', '24,16918': 'bv'})
inp = 'input [5:0] pal, f9a, input coco, ag, gm1, gm2, css, hbl, vbl, bh, bv'
body = """  wire [5:0] rgb; wire bl; gime87_blank n(hbl, vbl, bl);
  gime87_border b(.border(bh | bv),.coco(coco),.blank(bl),.palette(pal),.ff9a(f9a),.ag(ag),.gm2(gm2),.gm1(gm1),.css(css),.rgb(rgb));"""
ok = run('border87', inp, body, {**{p: f'rgb[{5 - i}]' for i, p in enumerate(CELL)}, **{p: f'~rgb[{5 - i}]' for i, p in enumerate(DRV_)}, '7,10369': 'bl'}, given, ['gime87_border.v', 'gime87_blank.v'], mut=40)

# speed bit, Q and E: gates before the three flip-flops, and what leaves for the pins
F, Q, E = pins('9,9842,FF'), pins('8,9809,FF'), pins('9,11208,FF'); D = [pins(p + ',N87_DIV') for p in ('12,7120', '13,6703', '13,6005', '12,5655')]
g = {}
for n, d in zip(('c4', 'c8', 'c16', 'h0'), D): g[d[1]] = n; g[d[0]] = '~' + n
for n, d in (('fast', F), ('q', Q), ('e', E)): g[d[1]] = n; g[d[0]] = '~' + n
assert F[2] == Q[2] == E[2] == N_('9,11271') and E[3] == Q[1] and F[4] == D[3][1]; print('fast, Q, E: one clear (reset or TEST); E takes Q; fast is clocked by h0')
ok &= run('eq87', 'input c4, c8, c16, h0, fast, q, e', '', {Q[4]: '~(~c4 | ~(~fast | c8))', E[4]: '~(~c4 | ~(fast | ~c8))', Q[3]: 'fast ? c16 : h0', '8,10860': 'q', '9,11666': 'e'}, g, [], mut=12)

# colour phase line: eight latches, each on the other half of the crystal from the one before it
T = [pins(p + ',N87_PH') for p in ('8,8692', '8,9215', '7,7472', '7,8030', '9,8308', '9,8587', '9,8866', '8,8413')]; CK = pins('9,9237,N87_CLK')
for i, t in enumerate(T):
    assert t[3:] == ([CK[1], CK[0]] if i % 2 == 0 else [CK[0], CK[1]]), (i, t, CK)
    assert t[2] == (T[i - 1][0] if i else N_('10,9816')), (i, t)
print('phase line: eight latches in a row, alternate halves of the crystal; the first takes crystal / 8')
g = {}
for i, t in enumerate(T): g[t[0]] = f'line[{i}]'; g[t[1]] = f'~line[{i}]'
for i, p in enumerate(CELL): g[p] = f'pal[{5 - i}]'
g.update({'7,10369': 'blank', '12,11486': 'csync', '8,7192': 'win', "6,3452": "1'b0"})
q = pins('37,14121,LAT'); g[q[0]] = 'mono'; g[q[1]] = '~mono'; q = pins('37,14680,LAT'); g[q[0]] = 'bpi'; g[q[1]] = '~bpi'
ok &= run('comp87', 'input [7:0] line, input [5:0] pal, input blank, csync, win, mono, bpi', """  wire a, b, c, x, y, z;
  gime87_composite m(.line(line),.pal(pal),.mono(mono),.bpi(bpi),.burst_win(win),.blank(blank),.csync(csync),.a(a),.b(b),.c(c)); gime87_composite_drv d(a, b, c, x, y, z);""",
  {'35,13631': 'x', '10,5268': 'y', '35,13422': 'z'}, g, ['gime87_composite.v'], mut=48)
sys.exit(not ok)
