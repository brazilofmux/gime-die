# Switch-level check of the 1987's border colour cell (six copies: 5 9237, 5 10004, 6 10772, 5 8224 flipped; 7 9406, 6 8114), read from the mean pictures.
# Comments = rows from the select end (true row = that - 4). Pins: s1 = CoCo mode bit, old = CoCo 1/2 colour, ff9a, pal = palette (two pins, joined
# outside), s2 = border, blank, out = row +575.   Transistors: (gate, node, node). Narrow strip = N, wide strip = P.
import itertools, muxsim86
C = dict(
 N=[('s1','gnd','ns1'),
    ('s1','gnd','a1'), ('old','a1','m1'), ('ff9a','m1','a2'), ('ns1','a2','gnd'),          # 49 73 | 90 | 107 128
    ('s1','gnd','a3'), ('pal','a3','m2'), ('pal','m2','a4'), ('ns1','a4','gnd'),           # 158 177 | 195 | 215 235
    ('s2','gnd','a5'), ('m1','a5','z'), ('m2','z','a6'), ('ns2','a6','gnd'),               # 265 285 | 300 | 319 350.  m1 comes down the right edge, x +350, from its via at 92
    ('s2','gnd','ns2'),
    ('z','nn','a7'), ('nb','a7','gnd'), ('blank','gnd','nb'),                              # 437 458 | gnd 472 | 490; nb = metal bar 507 (N) to 498 (P)
    ('nn','gnd','out')],                                                                   # 562
 P=[('s1','vdd','ns1'),
    ('ns1','vdd','b1'), ('old','b1','m1'), ('ff9a','m1','b2'), ('s1','b2','vdd'),          # 71 90 | 107 | 126 144
    ('ns1','vdd','b3'), ('pal','b3','m2'), ('pal','m2','b4'), ('s1','b4','vdd'),           # 176 196 | 210 | 226 246
    ('ns2','vdd','b5'), ('m1','b5','z'), ('m2','z','b6'), ('s2','b6','vdd'),               # 276 296 | 310 | 326 344
    ('s2','vdd','ns2'),
    ('z','vdd','nn'), ('nb','nn','vdd'), ('blank','vdd','nb'),                             # 434 | 446 | 458 | vdd 470 | 485
    ('nn','vdd','out'), ('nn','out','vdd')])                                               # 544 570
if __name__ == '__main__':
    n = 0; pins = ('s1','old','ff9a','pal','s2','blank')
    for bits in itertools.product((0, 1), repeat=6):
        i = dict(zip(pins, bits)); v = muxsim86.run(C, i)
        want = (not i['blank']) and (i['pal'] if not i['s2'] else i['old'] if i['s1'] else i['ff9a'])
        assert v.get('out') == int(want), (i, v); assert all(k in v for k in ('m1','m2','z','nn','nb')), ('float', i); n += 1
    print(f'border colour cell: {n} input states, no float, no short; out = the selected colour bit, 0 when blanked')
