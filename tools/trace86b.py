# Wire extraction v2: directional runs with crossing gaps bridged; H and V join only at detected vias.
# usage: trace86b.py stitch.png x0 y0 x1 y1 out_prefix   (works at 1/2 of the stitch)
import sys, json, numpy as np, os
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from scipy import ndimage as nd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from cellsim import ncc_map
src,x0,y0,x1,y1,out=sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6]
S=2; big=Image.open(src)
g=np.asarray(big.crop((x0,y0,x1,y1)).reduce(S),np.float32)
vt=np.asarray(big.crop((13420-30,14410-30,13420+30,14410+30)).reduce(S),np.float32)  # via template (from the corner via)
bg=nd.median_filter(g[::4,::4],size=25); bg=nd.zoom(bg,(g.shape[0]/bg.shape[0],g.shape[1]/bg.shape[1]),order=1)
d=g-bg; m=d>np.percentile(d,72); m=nd.binary_opening(m,np.ones((3,3)))
W=16; L=6*W
H=nd.binary_closing(nd.binary_opening(m,np.ones((6,L))),np.ones((1,int(2.2*W))))   # bridge crossings
V=nd.binary_closing(nd.binary_opening(m,np.ones((L,6))),np.ones((int(2.2*W),1)))
# vias
c=ncc_map(vt-vt.mean(),g); pk=(c==nd.maximum_filter(c,size=20))&(c>float(sys.argv[7]) if len(sys.argv)>7 else c>0.6)
vy,vx=np.nonzero(pk); oy,ox=vt.shape[0]//2,vt.shape[1]//2
vias=[(int(y+oy),int(x+ox)) for y,x in zip(vy,vx)] if c.shape==g.shape else [(int(y+oy),int(x+ox)) for y,x in zip(vy,vx)]
Hl,nH=nd.label(H); Vl,nV=nd.label(V)
par=list(range(1+nH+nV))
def f(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
used=[]
r=8
for y,x in vias:
    hs=set(np.unique(Hl[max(y-r,0):y+r,max(x-r,0):x+r]))-{0}; vs=set(np.unique(Vl[max(y-r,0):y+r,max(x-r,0):x+r]))-{0}
    ids=[h for h in hs]+[nH+v for v in vs]
    for a in ids[1:]: par[f(a)]=f(ids[0])
    if hs and vs: used.append((y,x))
nets={}
for k in range(1,1+nH+nV): nets.setdefault(f(k),[]).append(k)
rng=np.random.default_rng(3); col={k:rng.integers(70,255,3) for k in nets}
rgb=np.stack([np.clip(g/g.max()*90,0,255)]*3,-1).astype(np.uint8)
lutH=np.zeros((nH+1,3),np.uint8); lutV=np.zeros((nV+1,3),np.uint8)
for k in range(1,nH+1): lutH[k]=col[f(k)]
for k in range(1,nV+1): lutV[k]=col[f(nH+k)]
rgb[Hl>0]=lutH[Hl[Hl>0]]; rgb[Vl>0]=lutV[Vl[Vl>0]]
for y,x in used: rgb[max(y-3,0):y+3,max(x-3,0):x+3]=255
Image.fromarray(rgb).save(out+'_nets.png')
print('H',nH,'V',nV,'vias found',len(vias),'joining H+V',len(used),'nets',len(nets))
