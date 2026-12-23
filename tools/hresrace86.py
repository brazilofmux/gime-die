# 1986: what the row-length selects do for a moment when FF99 changes HRES in graphics mode. Event order from the traced gates only.
# Every gate edge gets its own random delay (spread below): a statement about gate counts, NOT a measurement; wire lengths and transistor sizes are left out.
import random, collections
N = lambda *a: 1 - min(a)          # NAND
R = lambda *a: 1 - max(a)          # NOR
G = {                              # name: (function, inputs), graphics, CoCo 3 mode, text terms off
 'a0': (lambda h: N(1-h), ['h0']), 'b0': (lambda a: N(a), ['a0']), 'x5': (R, ['b0']),              # latch inverse, col 9 16531, 18693, col 14 17365
 'n2': (R, ['h2']), 'p1': (N, ['n2']), 'p': (N, ['p1']), 'np': (R, ['p']),                          # col 1 18417, 21299, 21683, col 8 21624
 'g1': (N, ['h1']), 'h1b': (N, ['g1']), 'n1': (R, ['h1b']), 'q1': (N, ['n1']), 'q': (N, ['q1']), 'nq': (R, ['q']),  # col 14 12087, 11561, col 1 20080, 20565, 21474, col 8 21203
 'm16': (R, ['np','nq']), 'm32': (R, ['np','q']), 'm64': (R, ['p','nq']), 'm128': (R, ['p','q'])}
def settle(v):
    for _ in range(20):
        for g,(f,i) in G.items(): v[g] = f(*[v[k] for k in i])
    return v
def run(a, b, spread, rnd):
    bits = lambda w: {'h2': w>>2&1, 'h1': w>>1&1, 'h0': w&1}
    v = settle(bits(a)); d = {(g,e): 1 + spread*rnd.random() for g in G for e in (0,1)}
    ev = [(0.0, k, x) for k, x in bits(b).items() if v[k] != x]; seq = []; pend = {}
    def show(): return '+'.join(m[1:] for m in ('m16','m32','m64','m128') if v[m]) or 'none', v['x5']
    seq.append((0, show()))
    while ev:
        ev.sort(); t = ev[0][0]; now = [e for e in ev if e[0] == t]; ev = [e for e in ev if e[0] != t]
        for _, k, x in now: v[k] = x
        for g,(f,i) in G.items():
            y = f(*[v[k] for k in i]); 
            cur = [e for e in ev if e[1] == g]
            if (cur[-1][2] if cur else v[g]) != y:
                ev = [e for e in ev if e[1] != g]                      # a pulse shorter than the gate delay is swallowed
                if v[g] != y: ev.append((t + d[g,y], g, y))
        if show() != seq[-1][1]: seq.append((t, show()))
    return seq
if __name__ == '__main__':
    W = {16:0, 20:1, 32:2, 40:3, 64:4, 80:5, 128:6, 160:7}
    for a, b in ((80,40),(40,80),(32,64),(64,32),(160,40),(40,160),(128,80),(80,128),(32,80),(80,32)):
        print(f'{a} -> {b}, equal delays:', ' > '.join(f'{s}{"x5/4" if x else ""}' for _,(s,x) in run(W[a], W[b], 0, random.Random(1))))
        c = collections.Counter(); r = random.Random(7)
        for _ in range(2000):
            q = run(W[a], W[b], 1.0, r); c[' > '.join(s for s,_ in [z for _,z in q])] += 1
        print('   random 1 to 2:', '; '.join(f'{n/20:.0f}% {s}' for s, n in c.most_common(4)))
