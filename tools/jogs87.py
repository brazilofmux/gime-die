# Two joints nets87.py misses: a wire that shifts to the next track (jog), and a wire that passes over a bare supply strip (tap) of a cell column.
# usage: jogs87.py dir -> dir/nets87j.npz (same fields as nets87.npz, new roots; plus jog and tap lists)
import numpy as np,sys
S=sys.argv[1]; z=dict(np.load(S+'/nets87.npz')); seg,root=z['seg'],z['root']; M=np.load(S+'/avg87.npy',mmap_mode='r')
V=np.loadtxt('maps/vias87.csv',delimiter=',',skiprows=1); V=V[V[:,2]>=1.0]
up={int(r):int(r) for r in set(root)}
def fnd(a):
    while up[a]!=a: up[a]=up[up[a]]; a=up[a]
    return a
from scipy.spatial import cKDTree
KT=cKDTree(V[:,:2]); via=lambda x,y,r=20: KT.query((x,y))[0]<r
lum=lambda x,y,w=4: float(M[int(y)-w:int(y)+w+1,int(x)-w:int(x)+w+1].mean())
XC=[int(np.load(f'{S}/c87_{c:02d}.npz')['x']) for c in range(38)]; XT,XB=XC[:14],XC[14:]
jog=[]; tap=[]; used=set()
for l,step in ((1,(5,150)),(0,(5,115))):        # H tracks 35 apart, V tracks 27; up to four tracks at once
    I=np.flatnonzero((seg[:,0]==l)&(seg[:,2]-seg[:,1]>40)); a,b=seg[I,1],seg[I,2]; ca,cb=seg[I,3],seg[I,4]
    for n,i in enumerate(I):
        d=np.abs(ca-cb[n]); g=a-b[n]; J=np.flatnonzero((d>step[0])&(d<step[1])&(g>-45)&(g<45))
        for m in J[np.argsort(d[J])]:                                # nearest first; one partner per end
            if m==n or (l,int(i),1) in used or (l,int(I[m]),0) in used: continue
            xe,xs,ye,ys=b[n],a[m],cb[n],ca[m]; xx,yy=((xe+xs)/2,(ye+ys)/2)[::1 if l==1 else -1]
            if any(abs(xx-q)<172 for q in (XT if yy<12400 else XB)): continue        # channels only
            P=lambda u,v: (u,v) if l==1 else (v,u)
            if via(*P(xe,ye)) or via(*P(xs,ys)) or via(*P(xe+12,ye),14) or via(*P(xs-12,ys),14): continue
            best=0
            for xm in np.arange(min(xe,xs)-14,max(xe,xs)+15,3):      # bright all the way across the step?
                t=min(lum(*P(xm,v),3) for v in np.linspace(ye,ys,9+int(d[m]/8))); best=max(best,t)
            if best>150: used|={(l,int(i),1),(l,int(I[m]),0)}; jog.append((l,(xe+xs)/2,(ye+ys)/2,best,seg[I[n]][0],root[I[n]],root[I[m]],d[m])); up[fnd(int(root[I[n]]))]=fnd(int(root[I[m]]))
thru=[]                                                             # a wire that goes straight on through a via: two collinear pieces, one via shared by both ends
for l in (0,1):
    I=np.flatnonzero((seg[:,0]==l)&(seg[:,2]-seg[:,1]>12)); tr={}
    for i in I: tr.setdefault(round(seg[i,5]/12),[]).append(i)
    for i in I:
        for k in (-1,0,1):
            for m in tr.get(round(seg[i,5]/12)+k,[]):
                g=seg[m,1]-seg[i,2]
                if m==i or not 0<g<46 or abs(seg[m,3]-seg[i,4])>7 or root[m]==root[i]: continue
                mid,cr=(seg[m,1]+seg[i,2])/2,(seg[m,3]+seg[i,4])/2; x,y=(mid,cr) if l==1 else (cr,mid)
                if any(abs(x-q)<172 for q in (XT if y<12400 else XB)): continue
                if len(KT.query_ball_point((x,y),30))==1 and KT.query((x,y))[0]<13: thru.append((x,y)); up[fnd(int(root[i]))]=fnd(int(root[m]))
print('straight through a via',len(thru))
# taps: every row that has an end on both sides, bright over at least most of the cell on its centre line, with clean dark edges
src=open(__file__.replace('jogs87','at87')).read().replace('nets87j','nets87'); exec(src[:src.index("a=sys.argv[2:]")])
fr=[]
for c in X:
    for e in E:
        if e[0]!=c or e[2]!='L': continue
        for r in E:
            if r[0]==c and r[2]=='R' and abs(r[1]-e[1])<8:
                x0,x1=e[3]+4,r[3]-4; ys=np.interp(np.arange(x0,x1),[x0,x1],[e[1],r[1]]).astype(int); xs=np.arange(x0,x1)
                q=np.max([np.mean([M[ys+k+j,xs] for j in range(-6,7)],0) for k in (-2,0,2)],0); s=float((q>135).mean()); fr.append((s,c,e[1],e[4],r[4]))
                if s>.52: tap.append((c,e[1],s)); up[fnd(e[4])]=fnd(r[4])
new=np.array([fnd(int(r)) for r in root]); z=dict(np.load(S+'/nets87.npz')); z['root']=new; z['jog']=np.array([j[1:4] for j in jog]); z['tap']=np.array(tap); np.savez(S+'/nets87j.npz',**z)
print('by tracks',np.bincount([round(j[7]/(35 if j[0]==1 else 27)) for j in jog])); print('jogs',len(jog),'taps',len(tap),'nets',len(set(root)),'->',len(set(new)))
print(np.histogram([v[0] for v in fr],bins=np.arange(.1,1.02,.04)))
for c,y in ((28,19603),(28,19638),(28,19673),(27,19290),(27,19323),(29,20650),(29,20825),(29,19671),(28,19184),(25,19605)): print(c,y,[round(v[0],2) for v in fr if v[1]==c and abs(v[2]-y)<8])
