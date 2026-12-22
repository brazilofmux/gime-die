# Switch-level check of the circuit read from type 149 (positions are x,y in the 1.26 px/metal px cell frame).
# Left strip and right strip are opposite transistor types; try both assignments. SL/SR = left/right supply rails.
import itertools
L = [('D', 'Y', 'l1'), ('CB', 'l1', 'SL'), ('C', 'SL', 'l2'), ('FB', 'l2', 'Y'), ('CLR', 'Y', 'X'), ('X', 'SL', 'FB')]
R = [('D', 'SR', 'r1'), ('C', 'r1', 'X'), ('CB', 'X', 'r2'), ('FB', 'r2', 'SR'), ('CLR', 'SR', 'X'), ('X', 'SR', 'FB')]
# contacts: Y (176,43)+(176,173) strap x=168; X (308,107)+(308,194)+(176,211)+pads (209,222),(274,225); FB (176,258)+(308,266)
#           +pad (214,158) strap x=242; D pad (274,40); C port (66,123); CB pad (203,92)+(268,118), port (418,92); CLR port (418,202)
def settle(inp, st, leftN):
    """returns (state, short?) ; undriven nodes keep their old value"""
    st = dict(st); short = False
    for _ in range(12):
        v = {**st, **inp, 'SL': 0 if leftN else 1, 'SR': 1 if leftN else 0}; p = {n: n for n in ('SL', 'SR', 'X', 'Y', 'FB', 'l1', 'l2', 'r1', 'r2')}
        def f(n):
            while p[n] != n: n = p[n]
            return n
        for net, on in ((L, 1 if leftN else 0), (R, 0 if leftN else 1)):
            for g, a, b in net:
                if v[g] == on: p[f(a)] = f(b)
        short = f('SL') == f('SR'); new = dict(st)
        for n in ('X', 'FB'):
            if f(n) == f('SL'): new[n] = v['SL']
            elif f(n) == f('SR'): new[n] = v['SR']
        if new == st: break
        st = new
    return st, short
if __name__ == '__main__':
    for leftN in (True, False):
        print('left strip =', 'N' if leftN else 'P')
        for clr, c, d in itertools.product((0, 1), repeat=3):
            r = []
            for q in (0, 1):
                s, sh = settle(dict(D=d, C=c, CB=1 - c, CLR=clr), dict(X=1 - q, FB=q), leftN); r.append(f"{q}->{s['FB']}{' SHORT' if sh else ''}{'' if s['X'] != s['FB'] else ' BAD'}")
            print(f'  CLR {clr} C {c} D {d}:  stored', ', '.join(r))
