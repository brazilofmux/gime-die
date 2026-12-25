# Switch-level check of the two selector cells, read from the transistor and metal photos of the 1986 (look86.py). Narrow strip = N, wide strip = P.
#   type 150, two-way:  column 9 15745-15955.   d0 = pin +35 from the select end, d1 = pin +140.
#   type 56, four-way:  column 17 16205-16640, metal compared in three more copies (17 15214, 15 21293, 14 19410).
#                       a, b, c, d = pins +35, +105, +140, +175 from the S1 end.
# (gate, node, node), in cell order. Every input state must drive the output to one rail, with no float and no short, and give the stated function.
import itertools
T150 = dict(
    N=[('s', 'gnd', 'ns'), ('s', 'gnd', 'n1'), ('d0', 'n1', 'x'), ('d1', 'x', 'n2'), ('ns', 'n2', 'gnd'), ('x', 'gnd', 'out')],
    P=[('s', 'vdd', 'ns'), ('ns', 'vdd', 'p1'), ('d0', 'p1', 'x'), ('d1', 'x', 'p2'), ('s', 'p2', 'vdd'), ('x', 'vdd', 'out')])
T56 = dict(
    N=[('s1', 'gnd', 'ns1'),
       ('s1', 'gnd', 'n1'), ('a', 'n1', 'm1'), ('b', 'm1', 'n2'), ('ns1', 'n2', 'gnd'),            # 16258, 16284, 16318, 16338
       ('s1', 'gnd', 'n3'), ('c', 'n3', 'm2'), ('d', 'm2', 'n4'), ('ns1', 'n4', 'gnd'),            # 16367, 16385, 16420, 16440
       ('s2', 'gnd', 'n5'), ('m1', 'n5', 'out'), ('m2', 'out', 'n6'), ('ns2', 'n6', 'gnd'),        # 16477, 16493, 16530, 16568
       ('s2', 'gnd', 'ns2')],                                                                       # 16597
    P=[('s1', 'vdd', 'ns1'),
       ('ns1', 'vdd', 'p1'), ('a', 'p1', 'm1'), ('b', 'm1', 'p2'), ('s1', 'p2', 'vdd'),
       ('ns1', 'vdd', 'p3'), ('c', 'p3', 'm2'), ('d', 'm2', 'p4'), ('s1', 'p4', 'vdd'),
       ('m1', 'vdd', 'p5'), ('ns2', 'p5', 'out'), ('m2', 'out', 'p6'), ('s2', 'p6', 'vdd'),        # 16490, 16510, 16545, 16565
       ('s2', 'vdd', 'ns2')])
def run(cell, inp):
    v = dict(inp, gnd=0, vdd=1)
    while True:
        new = {}
        for r, val in (('gnd', 0), ('vdd', 1)):
            seen, todo = {r}, [r]
            while todo:
                q = todo.pop()
                for net, on in (('N', 1), ('P', 0)):
                    for g, x, y in cell[net]:
                        if v.get(g) == on and q in (x, y):
                            z = y if q == x else x
                            if z not in seen: seen.add(z); todo.append(z)
            for z in seen:
                assert new.get(z, val) == val, ('short', inp, z); new[z] = val
        assert all(new.get(k, q) == q for k, q in inp.items()); new.update(inp)
        if new == v: return v
        v = new
def check(name, cell, pins, f):
    n = 0
    for bits in itertools.product((0, 1), repeat=len(pins)):
        i = dict(zip(pins, bits)); o = run(cell, i); assert o['out'] == f(i), (name, i, o.get('out')); n += 1
    print(name, n, 'states right, no float, no short')
if __name__ == '__main__':
    check('two-way: select 1 passes +35, select 0 passes +140;', T150, ('s', 'd0', 'd1'), lambda i: i['d0'] if i['s'] else i['d1'])
    check('four-way: S2 1 = +35/+105, S2 0 = +140/+175, first of each at S1 1;', T56, ('s1', 's2', 'a', 'b', 'c', 'd'), lambda i: (i['a'] if i['s1'] else i['b']) if i['s2'] else (i['c'] if i['s1'] else i['d']))
