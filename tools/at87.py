# What is at a cell: every wire end of a 1987 column between two rows, and where those wires go.  usage: at87.py dir column y0 y1 [column y0 y1 ...]
# A row with an end on both sides (marked =) is often one wire passing over the cell.
import numpy as np,sys
S=sys.argv[1]; z=np.load(S+'/nets87k.npz'); seg,root=z['seg'],z['root']; cells={c:np.load(f'{S}/c87_{c:02d}.npz') for c in range(38)}; X={c:int(cells[c]['x']) for c in cells}
def cell(c,y):
    b=[(p[2],int(p[3]),int(p[0]),int(p[1]),'u' if p[4] else '') for p in cells[c]['cells'] if p[0]-3<=y<=p[1]+3]
    if not b: return 'gap'
    b=max(b); return 't%d%s[%d+%d]'%(b[1],b[4],b[2],(b[3]-y) if b[4] else y-b[2])+('' if b[0]>.5 else '?')
field=lambda c,y: (2950<y<11800) if c<14 else (13150<y<21150)
E=[]
for i in np.flatnonzero(seg[:,0]==1):
    l,p,q,c0,c1,cm=seg[i]
    if q-p<45: continue
    for x,y,s in ((p,c0,'R'),(q,c1,'L')):
        for c in X:
            if field(c,y) and abs(x-X[c])<178 and (s=='R')==(x>X[c]): E.append((c,int(round(y)),s,int(x),int(root[i])))
by={}
for e in E: by.setdefault(e[4],[]).append(e)
a=sys.argv[2:]
for k in range(0,len(a),3):
    c,y0,y1=(int(v) for v in a[k:k+3]); print('== column',c,y0,y1); 
    print('  cells',[('t%d%s'%(int(p[3]),'u' if p[4] else ''),int(p[0]),int(p[1]),round(float(p[2]),2)) for p in cells[c]['cells'] if p[1]>y0 and p[0]<y1])
    L=sorted({e for e in E if e[0]==c and y0<=e[1]<=y1},key=lambda e:(e[1],e[2]))
    for e in L:
        two=any(f[2]!=e[2] and abs(f[1]-e[1])<7 for f in L)
        v=[(int(q[3]),int(q[1]),int(q[2])) for q in seg[root==e[4]] if q[0]==0]
        print('  ',e[1],e[2],'=' if two else ' ',e[4],'V'+str(v)[:80] if v else '','->',' '.join(f'c{f[0]}:{f[1]}{f[2]}:{cell(f[0],f[1])}' for f in sorted(by[e[4]]) if f!=e)[:200])
