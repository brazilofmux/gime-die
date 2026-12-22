# Lists every wire that meets two or more pins in given stretches of columns, joined across the tile cuts.
# usage: pinnets86.py col:y0:y1 ...   L/R = left/right pin line of the column. BIG nets are left unjoined: they are usually tracer merges.
import sys,collections; R=[tuple(map(int,a.split(':'))) for a in sys.argv[1:]]; sys.argv=['x']; exec(open('tools/farnet86.py').read())
par={}; P={}
def fd(a):
    par.setdefault(a,a)
    while par[a]!=a: a=par[a]
    return a
for c,y0,y1 in R:
    for side,dx in (('L',-185),('R',185),('L',-150),('R',150)):
        for y in range(y0,y1,6):
            try: q=go(CC[c]+dx,y)
            except Exception: continue
            h=[t for t in q if t[0]=='H' and abs(t[1]-y)<6 and t[2]<=CC[c]+dx+25 and t[3]>=CC[c]+dx-25]
            if not h or (c,h[0][1],side) in P: continue
            s,big=full(CC[c]+dx,h[0][1]); k=(c,int(h[0][1]),side); P[k]=(s,big); fd(k)
            if not big:
                for t in s: par[fd(t)]=fd(k)
N=collections.defaultdict(list)
for k in P: N[fd(k)].append(k)
for ks in sorted(N.values(),key=lambda q:-len(q)):
    segs=set().union(*[P[k][0] for k in ks])
    if len(ks)<2: continue
    print(' '.join(f'{c}:{y}{s}' for c,y,s in sorted(ks)),'| V',' '.join(f'{x}[{a}-{b}]' for q,x,a,b in sorted(segs) if q=='V'))
big=[f'{c}:{y}{s}' for (c,y,s),(q,b) in sorted(P.items()) if b]
if big: print('BIG, not joined:',' '.join(big))
