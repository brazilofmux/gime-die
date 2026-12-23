import numpy as np,sys
S=sys.argv[1]; z=np.load(S+'/nets87.npz'); seg,root=z['seg'],z['root']; cells={c:np.load(f'{S}/c87_{c:02d}.npz') for c in range(38)}; X={c:int(cells[c]['x']) for c in cells}
def cell(c,y):
    b=[(p[2],int(p[3]),int(p[0]),'u' if p[4] else '') for p in cells[c]['cells'] if p[0]-3<=y<=p[1]+3]; return 't%d%s[%d]%.2f'%(max(b)[1],max(b)[3],max(b)[2],max(b)[0]) if b else 'gap'
def ends(r):
    o=set()
    for (l,p,q,c0,c1,cm) in seg[root==r]:
        if l!=1: continue
        for x,y,s in ((p,c0,'R'),(q,c1,'L')):
            for c in cells:
                inb=(2950<y<11800) if c<14 else (13150<y<21150)
                if inb and abs(x-X[c])<175 and (s=='R')==(x>X[c]): o.add((c,int(round(y)),s))
    return o
for c,y0,y1 in ((28,18905,19600),(28,19680,20945),(29,19395,20680)):
    print('== column',c,y0,y1); done=set()
    for i in np.flatnonzero(seg[:,0]==1):
        l,p,q,c0,c1,cm=seg[i]
        for x,y,s in ((p,c0,'R'),(q,c1,'L')):
            if y0<y<y1 and abs(x-X[c])<175 and (s=='R')==(x>X[c]) and q-p>60 and (root[i],s) not in done:
                done.add((root[i],s)); e=[k for k in ends(root[i]) if not(k[0]==c and abs(k[1]-y)<8 and k[2]==s)]
                print(int(y),s,'net',root[i],' '.join(f'c{a}:{b}{t}:{cell(a,b)}' for a,b,t in sorted(e))[:230])
