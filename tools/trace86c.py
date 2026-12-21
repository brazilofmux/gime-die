# Net extraction v3 on a stitched strip (works at half of the stitch, 1.26 px per metal px).
# H/V layers by directional opening, crossing gaps bridged; an H and a V join where their overlap lies at an end of either (L/T junction).
# usage: trace86c.py stitch.png metal_x0 metal_y0 out.npz
import sys, numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from scipy import ndimage as nd
src,mx0,my0,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
g=np.asarray(Image.open(src).reduce(2),np.float32)
bg=nd.median_filter(g[::4,::4],size=25); bg=nd.zoom(bg,(g.shape[0]/bg.shape[0],g.shape[1]/bg.shape[1]),order=1)[:g.shape[0],:g.shape[1]]
d=g-bg; m=d>np.percentile(d,70); m=nd.binary_opening(m,np.ones((3,3)))
W=15; L=5*W
H=nd.binary_closing(nd.binary_opening(nd.binary_closing(m,np.ones((1,9))),np.ones((6,L))),np.ones((1,int(2.4*W))))
V=nd.binary_closing(nd.binary_opening(nd.binary_closing(m,np.ones((9,1))),np.ones((L,6))),np.ones((int(float(__import__("os").environ.get("VB","2.4"))*W),1)))
Hl,nH=nd.label(H); Vl,nV=nd.label(V)
Hs=nd.find_objects(Hl); Vs=nd.find_objects(Vl)
ov=(Hl>0)&(Vl>0); ol,no=nd.label(ov)
pairs=[]
for k,sl in enumerate(nd.find_objects(ol),1):
    ys,xs=sl; cy=(ys.start+ys.stop)//2; cx=(xs.start+xs.stop)//2
    h=int(Hl[cy,cx]); v=int(Vl[cy,cx])
    if not h or not v: continue
    hy,hx=Hs[h-1]; vy,vx=Vs[v-1]
    hend=abs(cx-hx.start)<1.6*W or abs(cx-hx.stop)<1.6*W
    vend=abs(cy-vy.start)<1.6*W or abs(cy-vy.stop)<1.6*W
    if hend or vend: pairs.append((h,nH+v,cy,cx))
par=np.arange(1+nH+nV)
def f(a):
    r=a
    while par[r]!=r: r=par[r]
    while par[a]!=r: par[a],a=r,par[a]
    return r
for a,b,_,_ in pairs: par[f(a)]=f(b)
root=np.array([f(i) for i in range(1+nH+nV)])
np.savez_compressed(out,Hl=Hl,Vl=Vl,nH=nH,root=root,pairs=np.array(pairs),g=g.astype(np.uint8) if g.max()<256 else (g/g.max()*255).astype(np.uint8),origin=[mx0,my0])
print('H',nH,'V',nV,'junctions',len(pairs),'nets',len(set(root[1:])))
