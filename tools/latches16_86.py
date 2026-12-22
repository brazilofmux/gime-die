# Find the D latches of column 16, which latches86.py does not cover. A latch shows as a C row and a CB row one
# track apart that both belong to an already known register, with a CPU data wire one track the other side of C.
# Writes cells86/latches16.json. The hits were checked by eye with acidmetal86.py. ~10 s.
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.argv = ['x']
from busbits86 import *
X = 7060; P = 35
def both(cx, y): return {t for x in (-215, 215) for t in go(cx + x, y) if t[3] - t[2] > 40}
if __name__ == '__main__':
    cl = {i: {p: both(o['cx'], o['rows'][p] + N.dy(o)) for p in ('C', 'CB')} for i, o in L.items()}
    S = {b: set().union(*[set(n) for n in grow([go(*p) for p in q])]) for b, q in SEED.items()}
    out = []
    for y in range(2900, 24000, 5):
        c = both(X, y)
        for s in (1, -1):
            d = both(X, y + P * s) if c else set()
            g = [i for i in L if cl[i]['C'] & c and cl[i]['CB'] & d] if d else []
            if not g: continue
            bits = [b for b in S if S[b] & both(X, y - P * s)]
            if len(bits) != 1 or any(abs(o['rowC'] - y) < 60 for o in out): continue
            out.append(dict(col=16, rowC=y, flip=int(s < 0), bit=bits[0], clocked_with=g)); print(out[-1])
    json.dump(out, open(os.path.join(HERE, '../cells86/latches16.json'), 'w'), indent=0)
