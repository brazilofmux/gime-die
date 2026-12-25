# The analog pads (R, G, B, CVIDEO) of both chips: levels expected from the drawn size of their three resistors,
# beside Luc Dion's measured composite steps (gime-measurements, CC BY 4.0). usage: padlevels.py
# Every input switches one resistor to the supply or to ground; all three meet at the bond pad.
# So with linear resistors each input counts by its conductance, width / length in metal pixels.
# Width = outer edges of the contact boxes, length = edges of the gate plate, middle of the dark lines, on the median
# of the chip's four pads in the acid photo. The true edges lie a little inside; +-10 %.
S87 = {'c': (80.4, 55.5), 'a': (56.6, 54.5), 'b': (56.3, 145.6)}
S86 = {'c': (86.5, 63.2), 'a': (60.8, 57.6), 'b': (60.4, 148.8)}
LUC87 = [408, 177, 203, 389]; LUC86 = [339, 151, 243, 326]            # mV: sync-black, black-1, 1-2, 2-3
CODE = [('sync', ''), ('black', 'a'), ('grey 1', 'ab'), ('grey 2', 'bc'), ('grey 3', 'abc')]
def levels(g): t = sum(g.values()); return [sum(g[k] for k in on) / t for _, on in CODE]
def weights(s): a, b = s[0], s[1]; return {'a': a, 'b': b, 'c': s[2] + a}
drawn = lambda s: {k: w / l for k, (w, l) in s.items()}
rows = [('drawn 1987', drawn(S87)), ('Luc 1987', weights(LUC87)), ('drawn 1986', drawn(S86)), ('Luc 1986', weights(LUC86)), ('even 4:2:1', {'c': 4, 'a': 2, 'b': 1})]
print('%-12s %-17s %-32s %s' % ('', 'c : a : b', 'composite steps, % of full', 'R, G, B levels 0-3, %'))
for n, g in rows:
    l = levels(g); t = sum(g.values())
    print('%-12s %4.2f : %4.2f : 1    %-32s %s' % (n, g['c'] / g['b'], g['a'] / g['b'],
          '  '.join('%4.1f' % (100 * (q - p)) for p, q in zip(l, l[1:])),
          '  '.join('%3.0f' % (100 * v) for v in (0, g['a'] / t, (g['b'] + g['c']) / t, 1))))
