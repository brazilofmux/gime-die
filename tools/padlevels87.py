# The 1987's analog pads (R, G, B, CVIDEO): levels expected from the drawn size of their three resistors,
# beside Luc Dion's measured composite steps (gime-measurements, CC BY 4.0). usage: padlevels87.py
# Every input switches one resistor to the supply or to ground; all three meet at the bond pad.
# So with linear resistors each input counts by its conductance, width / length in metal pixels.
SIZE = {'c': (67.5, 47.5), 'a': (43.5, 42.0), 'b': (41.0, 133.0)}     # width, length (middle of the readings; +-10 %)
LUC87 = [408, 177, 203, 389]; LUC86 = [339, 151, 243, 326]            # mV: sync-black, black-1, 1-2, 2-3
CODE = [('sync', ''), ('black', 'a'), ('grey 1', 'ab'), ('grey 2', 'bc'), ('grey 3', 'abc')]
def levels(g): t = sum(g.values()); return [sum(g[k] for k in on) / t for _, on in CODE]
def weights(s): a, b = s[0], s[1]; return {'a': a, 'b': b, 'c': s[2] + a}
drawn = {k: w / l for k, (w, l) in SIZE.items()}
rows = [('drawn sizes', drawn), ('Luc 1987', weights(LUC87)), ('Luc 1986', weights(LUC86)), ('even 4:2:1', {'c': 4, 'a': 2, 'b': 1})]
print('%-12s %-17s %-32s %s' % ('', 'c : a : b', 'composite steps, % of full', 'R, G, B levels 0-3, %'))
for n, g in rows:
    l = levels(g); t = sum(g.values())
    print('%-12s %4.2f : %4.2f : 1    %-32s %s' % (n, g['c'] / g['b'], g['a'] / g['b'],
          '  '.join('%4.1f' % (100 * (q - p)) for p, q in zip(l, l[1:])),
          '  '.join('%3.0f' % (100 * v) for v in (0, g['a'] / t, (g['b'] + g['c']) / t, 1))))
