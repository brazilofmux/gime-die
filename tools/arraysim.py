# Does a bit of the MMU and palette memories come out as it was written? Both chips use the same block (1986 y = 1987 x - 96, 1986 x = 1987 y + 7820).
# Positions: 1987 metal photo, second bit row of the upper array (y 9380-9520); the other rows repeat every 140.
# Transistors from the acid photos, metal from the 1986's 50x photos. (kind, gate, node, node)
#   write:  processor data -> gate y 9433 of the upper three-state driver -> row 9398 -> via (4598,9407) -> upper bit line (row 9405)
#   cell:   access at x 4912: contact 9417 -> via (4903,9406) -> upper line; contact 9471 -> via (4903,9457) -> lower line (row 9460)
#           gate strip y 9396 pulls the TOP node and is tied by contact (4993,9464) to the BOTTOM node; strip 9493 the other way round
#   read:   lower line -> via (7906,9453) -> gate strip 9493-9497 (contact 7940) -> 7992 -> gate strip 9396 -> 8009 -> output (8398,9413)
# The lower write driver is NOT used here: how its row 9513 -> 9497 reaches the lower line is not read. The cell alone settles the sense.
import itertools
CELL = [('N', 'bot', 'gnd', 'top'), ('P', 'bot', 'vdd', 'top'), ('N', 'top', 'gnd', 'bot'), ('P', 'top', 'vdd', 'bot')]
WRITE = [('N', 'data', 'gnd', 'upper'), ('P', 'data', 'vdd', 'upper')]                    # enables on
READ = [('N', 'lower', 'gnd', 'm'), ('P', 'lower', 'vdd', 'm'), ('N', 'm', 'gnd', 'out'), ('P', 'm', 'vdd', 'out')]
def stable(net, v):                       # every node agrees with the rail its conducting transistors reach
    for n in {t[3] for t in net}:
        got = {1 if r == 'vdd' else 0 for k, g, r, d in net if d == n and v[g] == (k == 'N')}
        if got != {v[n]}: return False
    return True
def solve(net, fixed, names):
    out = []
    for bits in itertools.product((0, 1), repeat=len(names)):
        v = dict(zip(names, bits), **fixed)
        if stable(net, v): out.append(v)
    return out
if __name__ == '__main__':
    assert len(solve(CELL, {}, ['top', 'bot'])) == 2          # it holds either value
    for d in (0, 1):
        w, = solve(WRITE, {'data': d}, ['upper'])
        c, = solve(CELL, {'top': w['upper']}, ['bot'])        # top forced by the upper line, then left alone
        r, = solve(READ, {'lower': c['bot']}, ['m', 'out'])
        print(f"data {d}: upper line {w['upper']}, cell top {c['top']} bottom {c['bot']}, output {r['out']}")
        assert r['out'] == d
    print('a bit comes out as it was written')
