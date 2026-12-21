# Register an acid1 patch (rotated 180) to the 50x stitch and save a side-by-side + overlay.
# usage: overlay86.py sx0 sy0 sx1 sy1 out   (stitch px of tiles86/romsram86.png)
import sys, numpy as np, os
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
from scipy import ndimage as nd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from cellsim import ncc_map
G = os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=2.52; WM,HM=28708,24298
sx0,sy0,sx1,sy1=map(int,sys.argv[1:5]); out=sys.argv[5]
st=np.asarray(Image.open(G + '/tiles86/romsram86.png').crop((sx0,sy0,sx1,sy1)),np.float32)
st1=nd.zoom(st,1/P,order=1)                       # stitch at metal scale
mx0,my0=16300+sx0/P,3000+sy0/P; mx1,my1=16300+sx1/P,3000+sy1/P
pad=80
ax0,ay0=int(WM-mx1)-pad,int(HM-my1)-pad; ax1,ay1=int(WM-mx0)+pad,int(HM-my0)+pad
A=np.asarray(Image.open(G + '/1986 GIME/gime86acid1.tif').crop((ax0,ay0,ax1,ay1)).convert('L'),np.float32)[::-1,::-1]
def edge(x): x=nd.gaussian_filter(x,1.5); return np.hypot(nd.sobel(x,0),nd.sobel(x,1))
best=None
for s in (0.99,1.0,1.01):
    Az=nd.zoom(A,s,order=1); T=edge(st1)[10:-10,10:-10]; c=ncc_map(T-T.mean(),edge(Az))
    k=np.unravel_index(np.argmax(c),c.shape)
    if best is None or c[k]>best[0]: best=(c[k],s,k,Az)
v,s,(dy,dx),Az=best; dy-=10; dx-=10   # offset of stitch patch inside acid patch (in acid-rot px)
print('ncc',round(float(v),3),'scale',s,'offset',dy-pad,dx-pad)
h,w=st1.shape; Ac=Az[dy:dy+h,dx:dx+w]
Ab=np.asarray(Image.fromarray(Ac.astype(np.uint8)).resize((st.shape[1],st.shape[0]),Image.BICUBIC),np.float32)
def n(x): x=x-np.percentile(x,1); return np.clip(x/np.percentile(x,99)*255,0,255)
rgb=np.stack([n(st),n(Ab),n(st)*0.3+n(Ab)*0.7],-1).astype(np.uint8)
side=np.concatenate([np.stack([n(st)]*3,-1).astype(np.uint8),np.stack([n(Ab)]*3,-1).astype(np.uint8),rgb],1)
Image.fromarray(side).save(out)
