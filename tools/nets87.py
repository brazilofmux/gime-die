# Nets of the 1987 wiring channels. usage: nets87.py dir -> dir/nets87.npz and a self-check
#   segments = runs of the centre lines; a run is cut where the metal between two close vias is not bright;
#   vias join one H and one V segment; an H end meeting a V end or side with no via is a bend or T in one layer (counted apart)
import numpy as np,sys; from scipy import ndimage as nd; from scipy.spatial import cKDTree
S=sys.argv[1]; A=np.load(S+'/avg87.npy',mmap_mode='r'); H,W=A.shape
via=np.loadtxt('maps/vias87.csv',delimiter=',',skiprows=1); via=via[via[:,2]>=1.02][:,:2].astype(int)
TOP=[(9376,9657),(10129,10425),(10866,11168),(11614,11894),(12407,12689),(13130,13412),(14092,14366),(14945,15206),(15770,16041),(16651,16919),(17593,17859),(18625,18908),(19659,19921),(20650,20918)]
BOT=[(2977,3275),(3601,3882),(4149,4432),(4878,5162),(5499,5795),(6277,6577),(7009,7289),(7830,8099),(8694,8972),(9520,9779),(10563,10856),(11582,11853),(12516,12797),(13430,13713),(14247,14516),(15174,15455),(15993,16264),(16780,17046),(17537,17795),(18254,18522),(18967,19235),(19744,19994),(20525,20794),(21285,21560)]
def incell(x,y,m=45): return (2900<y<11800 and any(a-m<x<b+m for a,b in TOP)) or (13200<y<21200 and any(a-m<x<b+m for a,b in BOT))
def field(x,y): return (9150<x<21150 and 3050<y<11600) or (2850<x<21700 and 13450<y<20900) or (2850<x<21300 and 11990<y<12850)   # inside the supply rails
def runs(R,ax):
    """list of (cross position, start, stop) following a centre line that may wander sideways; ax = direction of the wire"""
    B=np.array(R) if ax==0 else np.array(R).T                         # wire runs along axis 0
    B=nd.binary_dilation(B,np.ones((1,3),bool)); B=nd.binary_closing(B,np.ones((11,1),bool)); L,n=nd.label(B,np.ones((3,3))); out=[]
    ys,xs=np.nonzero(L); l=L[ys,xs]; o=np.argsort(l,kind='stable'); ys,xs,l=ys[o],xs[o],l[o]; st=np.searchsorted(l,np.arange(1,n+2))
    for i in range(n):
        y=ys[st[i]:st[i+1]]; x=xs[st[i]:st[i+1]]
        if y.max()-y.min()<18: continue
        out.append((y,x))
    return out
def segs(ax):
    P=[]; pos=via if ax==0 else via[:,::-1]; T=cKDTree(pos)            # (cross, along)
    G=(lambda c,a:A[a,c]) if ax==0 else (lambda c,a:A[c,a])
    near={}
    for a,b in T.query_pairs(56,output_type='ndarray'):
        if abs(pos[a,0]-pos[b,0])<8:
            lo,hi=sorted((pos[a,1],pos[b,1])); c=(pos[a,0]+pos[b,0])//2
            mid=[int(G(slice(c-2,c+3),k).mean()) for k in range(lo+11,hi-10)]
            if mid and max(mid)<120: near.setdefault(int(lo+hi)//2,[]).append(int(c))
    for y,x in runs(np.load(S+('/rv87.npy' if ax==0 else '/rh87.npy'),mmap_mode='r'),ax):
        order=np.argsort(y,kind='stable'); y,x=y[order],x[order]; cuts=[k for k,cs in near.items() if y[0]+9<k<y[-1]-9 and any(abs(c-x[np.searchsorted(y,k)])<9 for c in cs)]
        for lo,hi in zip([y[0]]+sorted(cuts),sorted(cuts)+[y[-1]+1]):
            k=(y>=lo)&(y<hi)
            if k.sum()<20: continue
            u=np.arange(y[k][0],y[k][-1]+1); s=np.bincount(y[k]-u[0],weights=x[k],minlength=len(u)); n=np.bincount(y[k]-u[0],minlength=len(u))
            P.append((u[0],np.interp(u,u[n>0],(s/np.maximum(n,1))[n>0])))
    return P,sum(len(v) for v in near.values())
def windows(a):
    V,Hh=a
    # A vertical wire must show bright metal between any two horizontal wires that cross it. Where a stretch is bare or solid dark the wire is cut there.
    I={}
    for i,(a0,c) in enumerate(Hh):
        for k in range(a0//100,(a0+len(c)-1)//100+1): I.setdefault(k,[]).append(i)
    out=[]; cut=0
    for a0,c in V:
        a1=a0+len(c); xm=int(np.median(c)); rows=[]
        for i in I.get(xm//100,()):
            h0,hc=Hh[i]
            if h0<=xm<h0+len(hc) and a0-14<hc[xm-h0]<a1+14: rows.append(hc[xm-h0])
        w=np.array([A[a0+k,max(int(x)-2,0):int(x)+3].mean() for k,x in enumerate(np.rint(c))]); body=np.zeros(len(c),bool)
        for r in rows: body[max(0,int(r)-13-a0):max(0,int(r)+14-a0)]=True
        good=np.ones(len(c),bool); lit=0; L,n=nd.label(~body)
        for (s,) in nd.find_objects(L):
            q=w[s]; ln=len(q)
            if ln<4: continue
            if q.max()<158: good[s]=False; cut+=1
            else: lit+=ln
        if not lit and not (rows and len(c)<30): continue
        L,n=nd.label(good)
        for (s,) in nd.find_objects(L):
            if s.stop-s.start>=16 and (~body[s]).any() and w[s][~body[s]].max()>=158: out.append((a0+s.start,c[s]))
    return out,cut
import multiprocessing as mp
with mp.get_context('fork').Pool(2) as pool: (V,cv),(Hh,ch)=pool.map(segs,(0,1))
with mp.get_context('fork').Pool(6) as pool: q=pool.map(windows,[(V[i::6],Hh) for i in range(6)]); V=[s for p,_ in q for s in p]; wc=sum(c for _,c in q)
print('stretches with no metal, cut:',wc)
print('V segments',len(V),'H segments',len(Hh),'separate via pairs: one column',cv,'one row',ch)
def index(P):
    I={}
    for i,(a0,c) in enumerate(P):
        for k in range(a0//200,(a0+len(c)-1)//200+1): I.setdefault(k,[]).append(i)
    return I
IV,IH=index(V),index(Hh)
def clear(ax,cross,a,b):   # is there metal all the way along the wire from a to b?
    lo,hi=sorted((int(a),int(b))); c=int(cross); w=A[lo:hi+1,c-3:c+4].mean(1) if ax==0 else A[c-3:c+4,lo:hi+1].mean(0)
    n=7 if ax==0 else 13; d=w<85; return len(d)<n or not (nd.uniform_filter1d(d.astype(float),n)>.99).any()
def at(P,I,ax,cross,along,tol=9,ext=26):
    best=None
    for i in {q for k in {along//200,(along+ext)//200,(along-ext)//200} for q in I.get(k,())}:
        a0,c=P[i]; k=along-a0
        if -ext<=k<len(c)+ext:
            e=min(max(k,0),len(c)-1); d=abs(c[e]-cross); g=abs(k-e)
            if d<=tol and (g<14 or clear(ax,cross,along+(9 if e>k else -9),a0+e)) and (best is None or d+g<best[0]): best=(d+g,i)
    return None if best is None else best[1]
nv=len(V); par=list(range(nv+len(Hh)))
def f(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
ok=np.zeros((2,2),int); bad=[]; J=[]
for x,y in via:
    i,j=at(V,IV,0,x,y),at(Hh,IH,1,y,x)
    if i is not None and j is not None: par[f(i)]=f(nv+j); J.append((x,y,i,j))
    if field(x,y) and not incell(x,y):
        ok[int(i is not None),int(j is not None)]+=1
        if i is None or j is None: bad.append((x,y))
print('vias in channels: both layers',ok[1,1],'only V',ok[1,0],'only H',ok[0,1],'none',ok[0,0])
# a wire broken by a speck: two pieces of one layer in line, a short gap, and metal in the gap
mend=0
for ax,P,base in ((0,V,0),(1,Hh,nv)):
    st=np.array([(a0,c[0]) for a0,c in P],float); en=[(a0+len(c),c[-1]) for a0,c in P]; T=cKDTree(st*(1,4))
    for i,(e,x) in enumerate(en):
        for j in T.query_ball_point((e+8,4*x),26):
            if j!=i and st[j,0]>=e-4 and clear(ax,(x+st[j,1])/2,e,st[j,0]) and (A[int(e)-2:int(st[j,0])+3,int(x)] if ax==0 else A[int(x),int(e)-2:int(st[j,0])+3]).max()>165:
                par[f(base+i)]=f(base+j); mend+=1
print('breaks mended',mend)
VT=cKDTree(via); cnt=dict(via=0,bend=0,tee=0,cell=0,edge=0,loose=0); loose=[]; bends=[]
def ends(P,ax):
    for i,(a0,c) in enumerate(P):
        for a,cc in ((a0,c[0]),(a0+len(c)-1,c[-1])): yield i,(int(round(cc)),int(a)) if ax==0 else (int(a),int(round(cc)))
E=[(0,i,p) for i,p in ends(V,0)]+[(1,i,p) for i,p in ends(Hh,1)]; EP=np.array([p for _,_,p in E]); ET=cKDTree(EP)
for q,(l,i,p) in enumerate(E):
    if incell(*p): cnt['cell']+=1; continue
    if not field(*p): cnt['edge']+=1; continue
    if VT.query(p)[0]<27: cnt['via']+=1; continue
    o=[k for k in ET.query_ball_point(p,24) if E[k][0]!=l and VT.query(EP[k])[0]>=27]
    if o: cnt['bend']+=1; k=o[0]; par[f(i+nv*l)]=f(E[k][1]+nv*E[k][0]); bends.append(p); continue
    j=at(Hh,IH,1,p[1],p[0],14,0) if l==0 else at(V,IV,0,p[0],p[1],14,0)
    if j is not None:
        oth=(Hh if l==0 else V)[j]; e=[(oth[0],oth[1][0]),(oth[0]+len(oth[1])-1,oth[1][-1])]; e=[(a,c) if l==0 else (c,a) for a,c in e]
        if any(np.hypot(a-p[0],c-p[1])<40 and VT.query((a,c))[0]>=27 for a,c in e): cnt['bend']+=1; par[f(i+nv*l)]=f(j+nv*(1-l)); bends.append(p); continue
    # the wire goes on after a mended break: not an end
    if any(E[k][0]==l and E[k][1]!=i and f(E[k][1]+nv*l)==f(i+nv*l) for k in ET.query_ball_point(p,24)): cnt['mended']=cnt.get('mended',0)+1; continue
    if j is not None: cnt['tee']+=1; loose.append((*p,l,1)); continue
    cnt['loose']+=1; loose.append((*p,l,0))
print('segment ends',cnt)
root=np.array([f(i) for i in range(len(par))]); u,n=np.unique(root,return_counts=True); print('nets with 2+ segments',(n>1).sum(),'largest',np.sort(n)[-12:])
def rec(P,l): return [(l,a0,a0+len(c)-1,c[0],c[-1],np.median(c)) for a0,c in P]
np.savez(S+'/nets87.npz',seg=np.array(rec(V,0)+rec(Hh,1)),root=root,join=np.array(J),loose=np.array(loose),bad=np.array(bad),bends=np.array(bends))
