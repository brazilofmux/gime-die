# Two-layer Manhattan wire extraction from a 50x stitch crop.
# H layer = horizontal runs, V layer = vertical runs; an H and a V connect only where one ENDS on the other (L/T junction = via).
# usage: trace86.py stitch.png x0 y0 x1 y1 scale out_prefix
import sys, json, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from scipy import ndimage as nd
src,x0,y0,x1,y1,S,out=sys.argv[1],*map(int,sys.argv[2:7]),sys.argv[7]
im=Image.open(src).crop((x0,y0,x1,y1)); im=im.reduce(S)
g=np.asarray(im,np.float32)
bg=nd.median_filter(g[::4,::4],size=25); bg=nd.zoom(bg,(g.shape[0]/bg.shape[0],g.shape[1]/bg.shape[1]),order=1)
d=g-bg
W=int(round(10*4/S/2))   # approx wire width in px at this scale (≈8 px at 1/4)
m=d>np.percentile(d,72)
m=nd.binary_opening(m,np.ones((3,3)))
L=int(6*W)
H=nd.binary_opening(m,np.ones((max(W//2,2),L)))   # long horizontal runs
V=nd.binary_opening(m,np.ones((L,max(W//2,2))))
def segs(mask,horiz):
    lab,n=nd.label(mask); out=[]
    for i,sl in enumerate(nd.find_objects(lab),1):
        ys,xs=sl; out.append((ys.start,ys.stop,xs.start,xs.stop))
    return lab,out
Hl,Hs=segs(H,True); Vl,Vs=segs(V,False)
# union-find over H (ids 0..) and V (ids nH..)
nH=len(Hs); par=list(range(nH+len(Vs)))
def f(a):
    while par[a]!=a: par[a]=par[par[a]]; a=par[a]
    return a
tol=W*2; vias=[]
for j,(vy0,vy1,vx0,vx1) in enumerate(Vs):
    for i,(hy0,hy1,hx0,hx1) in enumerate(Hs):
        if hx1<vx0-tol or hx0>vx1+tol or hy1<vy0-tol or hy0>vy1+tol: continue
        vend = abs(vy0-hy0)<tol or abs(vy1-hy1)<tol or abs(vy0-hy1)<tol or abs(vy1-hy0)<tol   # V ends at the H
        hend = abs(hx0-vx0)<tol or abs(hx1-vx1)<tol or abs(hx0-vx1)<tol or abs(hx1-vx0)<tol   # H ends at the V
        if vend or hend:
            par[f(i)]=f(nH+j); vias.append(((vx0+vx1)//2,(hy0+hy1)//2))
nets={}
for k in range(len(par)): nets.setdefault(f(k),[]).append(k)
# render
rng=np.random.default_rng(1); col={r:rng.integers(60,255,3) for r in nets}
rgb=np.stack([g/g.max()*90]*3,-1).astype(np.uint8)
for i,_ in enumerate(Hs): rgb[Hl==i+1]=col[f(i)]
for j,_ in enumerate(Vs): rgb[Vl==j+1]=col[f(nH+j)]
Image.fromarray(rgb).save(out+'_nets.png')
json.dump({'scale':S,'origin':[x0,y0],'H':Hs,'V':Vs,'vias':vias,'nets':[v for v in nets.values()]},open(out+'_nets.json','w'),default=int)
print('H',len(Hs),'V',len(Vs),'vias',len(vias),'nets',len(nets),'multi-seg nets',sum(len(v)>1 for v in nets.values()))
