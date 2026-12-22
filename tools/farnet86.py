# Follows one metal wire across the tile cuts. usage: farnet86.py label=x:y[:V] ... (H row by default). BIG = too many joined pieces, distrust it.
import sys; A=sys.argv[1:]; sys.argv=['x']; exec(open('tools/cellnets86.py').read())
XC=[8681,11281,11394,15504,15556]
YC=[9509,12406,12494,13008,13169,15997,16010]
def near(v,L): return any(abs(v-c)<=22 for c in L)
def full(x,y,l='H'):
    segs=set(); todo=[(x,y,l)]; tried=set()
    while todo:
        x,y,l=todo.pop()
        if (x,y,l) in tried: continue
        tried.add((x,y,l))
        try: q=go(x,y,l)
        except Exception: continue
        for t in q:
            if t in segs: continue
            segs.add(t)
            if len(segs)>30: return segs,1
            k,c,a,b=t
            if k=='H':
                if near(b,XC):
                    for d in (30,75,130): todo+= [(b+d,c+e,'H') for e in (0,)]
                if near(a,XC):
                    for d in (30,75,130): todo+= [(a-d,c,'H')]
            else:
                if near(b,YC):
                    for d in (30,80,120): todo+=[(c,b+d,'V')]
                if near(a,YC):
                    for d in (30,80,120): todo+=[(c,a-d,'V')]
    return segs,0
for a in A:
    n,p=a.split('='); p=p.split(':'); s,big=full(int(p[0]),int(p[1]),p[2] if len(p)>2 else 'H')
    print(n,'BIG' if big else '','H',' '.join(f'{c}[{a}-{b}]' for k,c,a,b in sorted(s) if k=='H'),'| V',' '.join(f'{c}[{a}-{b}]' for k,c,a,b in sorted(s) if k=='V'))
